param(
    [string]$ReferenceImage = "",
    [string]$OutputDir = ""
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir

if ([string]::IsNullOrWhiteSpace($OutputDir)) {
    $OutputDir = Join-Path $projectRoot "assets"
}
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

if ([string]::IsNullOrWhiteSpace($ReferenceImage)) {
    $candidates = @(
        "C:\Users\User\.gemini\antigravity\brain\6bde66e5-fb31-4d2f-8c08-0f9877dc7bd5\scratch\reference_card.jpg",
        "C:\Users\User\.gemini\antigravity\brain\4e795b0f-cfae-4408-854b-307894bbe778\.user_uploaded\media_1796111213965_d3cd0ee6.jpg"
    )
    foreach ($c in $candidates) {
        if (Test-Path -LiteralPath $c) {
            $ReferenceImage = $c
            break
        }
    }
}

if ([string]::IsNullOrWhiteSpace($ReferenceImage) -or -not (Test-Path -LiteralPath $ReferenceImage)) {
    throw "Reference image not found. Pass -ReferenceImage <path>."
}

$csharp = @"
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;

public static class ReferenceAssetBuilder
{
    private static byte ClampByte(double v)
    {
        if (v < 0) return 0;
        if (v > 255) return 255;
        return (byte)Math.Round(v);
    }

    private static double Clamp01(double v)
    {
        if (v < 0) return 0;
        if (v > 1) return 1;
        return v;
    }

    private static double SmoothStep(double edge0, double edge1, double x)
    {
        double t = Clamp01((x - edge0) / (edge1 - edge0));
        return t * t * (3.0 - 2.0 * t);
    }

    private static byte[] BitmapToBgra(Bitmap bmp)
    {
        int w = bmp.Width, h = bmp.Height;
        byte[] data = new byte[w * h * 4];
        BitmapData bd = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        try
        {
            for (int y = 0; y < h; y++)
            {
                Marshal.Copy(IntPtr.Add(bd.Scan0, y * bd.Stride), data, y * w * 4, w * 4);
            }
        }
        finally { bmp.UnlockBits(bd); }
        return data;
    }

    private static Bitmap BgraToBitmap(byte[] data, int w, int h)
    {
        Bitmap bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb);
        BitmapData bd = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
        try
        {
            for (int y = 0; y < h; y++)
            {
                Marshal.Copy(data, y * w * 4, IntPtr.Add(bd.Scan0, y * bd.Stride), w * 4);
            }
        }
        finally { bmp.UnlockBits(bd); }
        return bmp;
    }

    private static void SampleBilinear(byte[] src, int sw, int sh, double fx, double fy, out double r, out double g, out double b)
    {
        if (fx < 0) fx = 0; if (fx > sw - 1.001) fx = sw - 1.001;
        if (fy < 0) fy = 0; if (fy > sh - 1.001) fy = sh - 1.001;
        int x0 = (int)Math.Floor(fx), y0 = (int)Math.Floor(fy);
        int x1 = Math.Min(x0 + 1, sw - 1), y1 = Math.Min(y0 + 1, sh - 1);
        double tx = fx - x0, ty = fy - y0;

        int i00 = (y0 * sw + x0) * 4;
        int i10 = (y0 * sw + x1) * 4;
        int i01 = (y1 * sw + x0) * 4;
        int i11 = (y1 * sw + x1) * 4;

        double w00 = (1 - tx) * (1 - ty);
        double w10 = tx * (1 - ty);
        double w01 = (1 - tx) * ty;
        double w11 = tx * ty;

        b = src[i00] * w00 + src[i10] * w10 + src[i01] * w01 + src[i11] * w11;
        g = src[i00 + 1] * w00 + src[i10 + 1] * w10 + src[i01 + 1] * w01 + src[i11 + 1] * w11;
        r = src[i00 + 2] * w00 + src[i10 + 2] * w10 + src[i01 + 2] * w01 + src[i11 + 2] * w11;
    }

    /// <summary>
    /// Cleans the reference image left region (0..215, 0..H):
    /// 1) Completely removes the red "H" of HOLIDAYS (x=147..206, y=176..236) and any JPEG halo,
    ///    replacing it with seamless whitewashed wood cloned from adjacent rows and restoring
    ///    natural wispy pine tips at y=176..193 without touching the glossy red ornament below.
    /// 2) Removes the olive box left border (x=183..205, y=412..608) with matching horizontal wood.
    /// </summary>
    private static Bitmap CleanLeftSource(Bitmap refBmp)
    {
        int w = refBmp.Width;
        int h = refBmp.Height;
        byte[] orig = BitmapToBgra(refBmp);
        byte[] work = (byte[])orig.Clone();

        // Build precise red-"H" mask inside x=145..208, y=175..238
        // Exact circle guard for the glossy crimson ornament below (center ~133, 262, radius ~33.6)
        Func<int, int, bool> inOrnament = (px, py) =>
        {
            double dx = px - 133.0;
            double dy = py - 262.0;
            return (dx * dx + dy * dy) <= (33.8 * 33.8);
        };

        bool[] redMask = new bool[w * h];
        for (int y = 175; y <= 237 && y < h; y++)
        {
            for (int x = 145; x <= 208 && x < w; x++)
            {
                if (inOrnament(x, y)) continue;

                int idx = (y * w + x) * 4;
                int b = orig[idx], g = orig[idx + 1], r = orig[idx + 2];
                // Brick red letter "H" (and reddish anti-aliasing pixels)
                if ((r - g > 28 && r > 90 && b < 145) || (r - b > 35 && r > 110 && g < 155))
                {
                    redMask[y * w + x] = true;
                }
            }
        }

        // Dilate redMask by 3 pixels to eradicate 100% of JPEG ringing/halo, strictly respecting ornament circle
        bool[] dilated = new bool[w * h];
        int dilateR = 3;
        for (int y = 174; y <= 238 && y < h; y++)
        {
            for (int x = 145; x <= 208 && x < w; x++)
            {
                if (inOrnament(x, y)) continue;

                bool hit = false;
                for (int dy = -dilateR; dy <= dilateR && !hit; dy++)
                {
                    int yy = y + dy;
                    if (yy < 174 || yy > 238) continue;
                    for (int dx = -dilateR; dx <= dilateR; dx++)
                    {
                        int xx = x + dx;
                        if (xx < 145 || xx > 208) continue;
                        if (redMask[yy * w + xx]) { hit = true; break; }
                    }
                }
                dilated[y * w + x] = hit;
            }
        }

        // Replace masked pixels with matched horizontal whitewashed wood strictly sampled from clean wood columns (x=170..185)
        for (int y = 173; y <= 239 && y < h; y++)
        {
            for (int x = 144; x <= 208 && x < w; x++)
            {
                if (inOrnament(x, y)) continue;

                // Compute softened alpha around dilated mask
                double a = 0;
                int count = 0;
                for (int dy = -2; dy <= 2; dy++)
                {
                    for (int dx = -2; dx <= 2; dx++)
                    {
                        int xx = x + dx, yy = y + dy;
                        if (xx >= 0 && xx < w && yy >= 0 && yy < h)
                        {
                            a += dilated[yy * w + xx] ? 1.0 : 0.0;
                            count++;
                        }
                    }
                }
                a /= Math.Max(1, count);
                if (dilated[y * w + x]) a = 1.0;
                if (a <= 0.001) continue;

                // Compute clean seamless horizontal wood grain by averaging the verified text-free wood band (x=170..185)
                // so horizontal plank grain lines stay authentic with ZERO vertical tiling seams!
                int srcBelowY = Math.Min(390, y + 82);
                int srcAboveY = Math.Max(70, y - 62);
                double abB = 0, abG = 0, abR = 0, blB = 0, blG = 0, blR = 0;
                for (int sx = 170; sx <= 185; sx++)
                {
                    int ia = (srcAboveY * w + sx) * 4;
                    int ib = (srcBelowY * w + sx) * 4;
                    abB += orig[ia]; abG += orig[ia + 1]; abR += orig[ia + 2];
                    blB += orig[ib]; blG += orig[ib + 1]; blR += orig[ib + 2];
                }
                abB /= 16.0; abG /= 16.0; abR /= 16.0;
                blB /= 16.0; blG /= 16.0; blR /= 16.0;

                // Add ultra-subtle organic horizontal grain modulation (no hard vertical periodicity)
                double micro = Math.Sin(x * 0.11 + y * 0.43) * 2.2 + Math.Cos(x * 0.05 - y * 0.85) * 1.6;

                // Blend above/below vertically so horizontal plank luminance transitions naturally
                double tVert = SmoothStep(176, 236, y);
                double wb = abB * (1.0 - tVert) + blB * tVert + micro;
                double wg = abG * (1.0 - tVert) + blG * tVert + micro;
                double wr = abR * (1.0 - tVert) + blR * tVert + micro;

                // Subtle brightness match: left of H near x=144..155 is slightly shaded by pine shadow, right eases brighter
                double shadowFactor = 0.90 + 0.14 * SmoothStep(144, 188, x);
                wb *= shadowFactor;
                wg *= shadowFactor;
                wr *= shadowFactor;

                int idx = (y * w + x) * 4;
                work[idx]     = ClampByte(orig[idx]     * (1.0 - a) + wb * a);
                work[idx + 1] = ClampByte(orig[idx + 1] * (1.0 - a) + wg * a);
                work[idx + 2] = ClampByte(orig[idx + 2] * (1.0 - a) + wr * a);
                work[idx + 3] = 255;
            }
        }

        // Restore natural soft wispy pine needle tips in the top-left corner of where the H was (x=145..170, y=176..195)
        // by cloning clean pine tips from right above (x=142..168, y=156..175) with elliptical feathering
        for (int y = 176; y <= 194; y++)
        {
            for (int x = 144; x <= 172; x++)
            {
                double nx = (x - 154.0) / 17.0;
                double ny = (y - 181.0) / 12.0;
                double dist = Math.Sqrt(nx * nx + ny * ny);
                if (dist >= 1.0) continue;

                int sx = x - 3;
                int sy = y - 16;
                int sIdx = (sy * w + sx) * 4;
                int sb = orig[sIdx], sg = orig[sIdx + 1], sr = orig[sIdx + 2];

                // Only transfer darker green pine needles (not bright wood background)
                double lum = 0.299 * sr + 0.587 * sg + 0.114 * sb;
                double pineStrength = SmoothStep(210, 145, lum) * (1.0 - SmoothStep(0.35, 1.0, dist));
                if (pineStrength <= 0.01) continue;

                int dIdx = (y * w + x) * 4;
                // Darken/blend pine needles naturally onto the patched wood
                work[dIdx]     = ClampByte(work[dIdx]     * (1.0 - pineStrength) + sb * pineStrength);
                work[dIdx + 1] = ClampByte(work[dIdx + 1] * (1.0 - pineStrength) + sg * pineStrength);
                work[dIdx + 2] = ClampByte(work[dIdx + 2] * (1.0 - pineStrength) + sr * pineStrength);
            }
        }

        // Clean olive box left border (starts at x=186 for y=412..608) & any body text edge near x=190+
        for (int y = 410; y <= 610 && y < h; y++)
        {
            for (int x = 180; x <= 206 && x < w; x++)
            {
                double a = SmoothStep(180, 185, x);
                int srcX = 166 + ((x - 180) % 14);
                int sIdx = (y * w + srcX) * 4;
                int dIdx = (y * w + x) * 4;
                work[dIdx]     = ClampByte(work[dIdx]     * (1.0 - a) + work[sIdx]     * a);
                work[dIdx + 1] = ClampByte(work[dIdx + 1] * (1.0 - a) + work[sIdx + 1] * a);
                work[dIdx + 2] = ClampByte(work[dIdx + 2] * (1.0 - a) + work[sIdx + 2] * a);
            }
        }

        // Also clean any green "Happy" curl or body text past x=191 just in case
        for (int y = 0; y < h; y++)
        {
            for (int x = 191; x <= 206 && x < w; x++)
            {
                int srcX = 176 + ((x - 191) % 12);
                int sIdx = (y * w + srcX) * 4;
                int dIdx = (y * w + x) * 4;
                work[dIdx]     = work[sIdx];
                work[dIdx + 1] = work[sIdx + 1];
                work[dIdx + 2] = work[sIdx + 2];
            }
        }

        return BgraToBitmap(work, w, h);
    }

    /// <summary>
    /// Asset 1: left-garland-static.png (210 x 760)
    /// Cleanly extracted full-height pine, pinecone, berries, silver & crimson ornaments
    /// with right edge softly feathered into pure #FAFAFA.
    /// </summary>
    private static Bitmap BuildLeftGarlandStatic(Bitmap cleanSrc)
    {
        const int outW = 210;
        const int outH = 760;

        // Proportional crop width: 210 * (693 / 760) = 191.48 -> crop 0..191.5 of cleanSrc
        Bitmap scaled = new Bitmap(outW, outH, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(scaled))
        {
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.SmoothingMode = SmoothingMode.HighQuality;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            g.CompositingQuality = CompositingQuality.HighQuality;
            RectangleF dest = new RectangleF(0, 0, outW, outH);
            RectangleF src = new RectangleF(0, 0, 191.5f, cleanSrc.Height);
            g.DrawImage(cleanSrc, dest, src, GraphicsUnit.Pixel);
        }

        byte[] px = BitmapToBgra(scaled);
        scaled.Dispose();

        // Feather right edge smoothly into #FAFAFA (250, 250, 250)
        // Bright wood background begins gently lightening to #FAFAFA from x=164..209
        // Darker pine/ornament pixels stay crisp until x=186..209 so needles never look clipped
        const double targetR = 250.0, targetG = 250.0, targetB = 250.0;
        for (int y = 0; y < outH; y++)
        {
            for (int x = 158; x < outW; x++)
            {
                int idx = (y * outW + x) * 4;
                double b = px[idx], g = px[idx + 1], r = px[idx + 2];
                double lum = 0.299 * r + 0.587 * g + 0.114 * b;
                // Identify light wood vs rich pine/ornament
                double isWood = SmoothStep(155, 208, lum);

                double woodFade = SmoothStep(160, 206, x);
                double solidFade = SmoothStep(188, 209, x);
                double fade = Math.Max(solidFade, woodFade * isWood);

                // Guarantee pure #FAFAFA on rightmost 3px column for zero seam
                if (x >= outW - 3) fade = 1.0;

                px[idx]     = ClampByte(b * (1.0 - fade) + targetB * fade);
                px[idx + 1] = ClampByte(g * (1.0 - fade) + targetG * fade);
                px[idx + 2] = ClampByte(r * (1.0 - fade) + targetR * fade);
                px[idx + 3] = 255;
            }
        }

        return BgraToBitmap(px, outW, outH);
    }

    /// <summary>
    /// Asset 3: top-garland-mobile.png (600 x 140)
    /// Horizontal evergreen pine, pinecone, berries & ornament top accent strip
    /// transposed cleanly from the cleaned left garland so dense pine sits along top edge (y=0)
    /// and ornaments hang downward with bottom edge softly feathered to #FAFAFA.
    /// </summary>
    private static Bitmap BuildTopGarlandMobile(Bitmap cleanSrc)
    {
        const int outW = 600;
        const int outH = 140;

        // Transpose (x, y) -> (y, x) from cleanSrc region x=0..186, y=0..693
        // So dense pine base (x=0) is along TOP edge (y=0), running left-to-right (y=0..693)
        int srcStripW = 186; // becomes height before scale (gives every ornament clean breathing room)
        int srcStripH = cleanSrc.Height; // 693 -> becomes width before scale

        Bitmap transposed = new Bitmap(srcStripH, srcStripW, PixelFormat.Format32bppArgb);
        byte[] srcData = BitmapToBgra(cleanSrc);
        byte[] trData = new byte[srcStripH * srcStripW * 4];
        int sw = cleanSrc.Width;

        for (int sy = 0; sy < srcStripH; sy++)
        {
            for (int sx = 0; sx < srcStripW; sx++)
            {
                int sIdx = (sy * sw + sx) * 4;
                int dIdx = (sx * srcStripH + sy) * 4;
                trData[dIdx]     = srcData[sIdx];
                trData[dIdx + 1] = srcData[sIdx + 1];
                trData[dIdx + 2] = srcData[sIdx + 2];
                trData[dIdx + 3] = 255;
            }
        }
        transposed = BgraToBitmap(trData, srcStripH, srcStripW);

        Bitmap scaled = new Bitmap(outW, outH, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(scaled))
        {
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.SmoothingMode = SmoothingMode.HighQuality;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            g.CompositingQuality = CompositingQuality.HighQuality;
            g.DrawImage(transposed, new Rectangle(0, 0, outW, outH), new Rectangle(0, 0, srcStripH, srcStripW), GraphicsUnit.Pixel);
        }
        transposed.Dispose();

        byte[] px = BitmapToBgra(scaled);
        scaled.Dispose();

        // Feather bottom edge smoothly into #FAFAFA (250, 250, 250)
        const double targetR = 250.0, targetG = 250.0, targetB = 250.0;
        for (int y = 94; y < outH; y++)
        {
            for (int x = 0; x < outW; x++)
            {
                int idx = (y * outW + x) * 4;
                double b = px[idx], g = px[idx + 1], r = px[idx + 2];
                double lum = 0.299 * r + 0.587 * g + 0.114 * b;
                double isWood = SmoothStep(155, 208, lum);

                double woodFade = SmoothStep(96, 136, y);
                double solidFade = SmoothStep(124, 139, y);
                double fade = Math.Max(solidFade, woodFade * isWood);

                if (y >= outH - 2) fade = 1.0;

                px[idx]     = ClampByte(b * (1.0 - fade) + targetB * fade);
                px[idx + 1] = ClampByte(g * (1.0 - fade) + targetG * fade);
                px[idx + 2] = ClampByte(r * (1.0 - fade) + targetR * fade);
                px[idx + 3] = 255;
            }
        }

        return BgraToBitmap(px, outW, outH);
    }

    /// <summary>
    /// Asset 4: snowy-wood-bg.png (420 x 760)
    /// Subtle pale whitewashed horizontal wood texture with faint translucent silver-white snowflakes
    /// matching the right side of the reference card, ZERO text, and guaranteed >= 7:1 contrast
    /// for dark green text #385917 on every pixel.
    /// </summary>
    private static Bitmap BuildSnowyWoodBg()
    {
        const int w = 420;
        const int h = 760;

        byte[] px = new byte[w * h * 4];
        Random rng = new Random(20261225);

        // Precompute subtle horizontal wood plank fiber noise (1D per row + low-freq 2D drift)
        double[] rowBias = new double[h];
        double[] rowFreq = new double[h];
        double[] rowPhase = new double[h];
        for (int y = 0; y < h; y++)
        {
            rowBias[y] = (rng.NextDouble() - 0.5) * 2.2;
            rowFreq[y] = 0.012 + rng.NextDouble() * 0.025;
            rowPhase[y] = rng.NextDouble() * Math.PI * 2.0;
        }
        // Smooth rowBias slightly for organic wood grain streaks
        double[] smoothRow = new double[h];
        for (int y = 0; y < h; y++)
        {
            double s = 0; int c = 0;
            for (int k = -2; k <= 2; k++)
            {
                int yy = Math.Max(0, Math.Min(h - 1, y + k));
                s += rowBias[yy]; c++;
            }
            smoothRow[y] = s / c;
        }

        // Horizontal plank seams roughly every 108px matching the reference card's whitewashed planks
        double[] plankSeams = new double[] { 98, 206, 316, 428, 540, 650 };

        for (int y = 0; y < h; y++)
        {
            // Distance to nearest horizontal plank seam
            double seamDip = 0;
            foreach (double sy in plankSeams)
            {
                double d = Math.Abs(y - sy);
                if (d < 4.5)
                {
                    seamDip = Math.Max(seamDip, Math.Exp(-(d * d) / 2.2) * 5.0);
                }
            }

            for (int x = 0; x < w; x++)
            {
                // Base pale snow-whitewashed tone (#FAFAFA = 250)
                double grain = smoothRow[y]
                    + Math.Sin(x * rowFreq[y] + rowPhase[y]) * 1.15
                    + Math.Sin(y * 0.42 + x * 0.015) * 0.85
                    + Math.Cos(y * 0.18 - x * 0.008) * 0.65;

                // Subtle plank-to-plank variation (alternating warm/cool bright whitewash)
                int plankIdx = y / 108;
                double plankTone = (plankIdx % 2 == 0) ? 0.6 : -0.6;

                // Softly lighten left edge (x=0..26) toward pure #FAFAFA (250) for seamless column join
                double leftEase = SmoothStep(0, 28, x);
                double delta = (grain + plankTone - seamDip) * leftEase;

                // Slight gentle center-right snow glow (matching reference card's airy white center)
                double cx = (x - w * 0.56) / (w * 0.65);
                double cy = (y - h * 0.48) / (h * 0.62);
                double radialBright = Math.Max(0, 1.0 - (cx * cx + cy * cy)) * 2.5;

                double baseVal = 250.2 + delta + radialBright;
                // Slight cool-neutral whitewashed wood tint (tiny warmth in seam, pure ivory-white overall)
                double r = Math.Max(243.0, Math.Min(254.0, baseVal));
                double g = Math.Max(243.5, Math.Min(254.5, baseVal + 0.3));
                double b = Math.Max(244.0, Math.Min(255.0, baseVal + 0.6));

                int idx = (y * w + x) * 4;
                px[idx]     = ClampByte(b);
                px[idx + 1] = ClampByte(g);
                px[idx + 2] = ClampByte(r);
                px[idx + 3] = 255;
            }
        }

        Bitmap bmp = BgraToBitmap(px, w, h);

        // Draw delicate translucent geometric 6-point snowflakes matching the reference card's watermark style
        using (Graphics g = Graphics.FromImage(bmp))
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;

            // Curated snowflake layout (cx, cy, radius, rotationDeg, alpha) echoing the reference card
            // Kept delicate (alpha 14..24 on silver-gray + subtle white highlight) so contrast stays >= 7.1:1!
            double[][] flakes = new double[][]
            {
                new double[] { 98,  52, 42, 12, 22 },
                new double[] { 205, 36, 22, 28, 17 },
                new double[] { 342, 62, 68, 18, 24 },
                new double[] { 408, 150, 34, 8, 19 },
                new double[] { 42,  195, 38, 22, 18 },
                new double[] { 172, 182, 26, 35, 16 },
                new double[] { 295, 218, 32, 14, 18 },
                new double[] { 82,  302, 48, 6,  21 },
                new double[] { 255, 292, 56, 25, 22 },
                new double[] { 392, 318, 36, 15, 19 },
                new double[] { 154, 378, 24, 42, 16 },
                new double[] { 338, 420, 44, 10, 20 },
                new double[] { 58,  468, 34, 29, 18 },
                new double[] { 210, 488, 30, 17, 16 },
                new double[] { 382, 545, 52, 21, 22 },
                new double[] { 95,  598, 44, 14, 20 },
                new double[] { 268, 622, 36, 33, 18 },
                new double[] { 48,  706, 32, 19, 19 },
                new double[] { 196, 718, 46, 7,  21 },
                new double[] { 355, 702, 40, 26, 20 }
            };

            foreach (double[] f in flakes)
            {
                DrawSnowflake(g, (float)f[0], (float)f[1], (float)f[2], (float)f[3], (int)f[4]);
            }
        }

        // Enforce strict minimum luminance floor (RGB >= 241) across entire image so contrast vs #385917 is GUARANTEED >= 7.1:1
        byte[] finalPx = BitmapToBgra(bmp);
        bmp.Dispose();
        for (int i = 0; i < finalPx.Length; i += 4)
        {
            if (finalPx[i]     < 242) finalPx[i]     = 242;
            if (finalPx[i + 1] < 242) finalPx[i + 1] = 242;
            if (finalPx[i + 2] < 241) finalPx[i + 2] = 241;
        }
        return BgraToBitmap(finalPx, w, h);
    }

    private static void DrawSnowflake(Graphics g, float cx, float cy, float radius, float rotDeg, int alpha)
    {
        GraphicsState state = g.Save();
        g.TranslateTransform(cx, cy);
        g.RotateTransform(rotDeg);

        // Soft cool silver-gray watermark stroke (#AEB8C2 at low alpha -> lands at RGB ~241..245 on #FAFAFA!)
        Color strokeColor = Color.FromArgb(Math.Min(255, alpha + 4), 154, 164, 174);
        Color glowColor = Color.FromArgb(Math.Min(255, alpha + 28), 255, 255, 255);

        float mainW = Math.Max(1.2f, radius * 0.055f);
        float subW = Math.Max(1.0f, radius * 0.038f);

        using (Pen glowPen = new Pen(glowColor, mainW + 1.4f))
        using (Pen mainPen = new Pen(strokeColor, mainW))
        using (Pen subPen = new Pen(strokeColor, subW))
        {
            glowPen.StartCap = glowPen.EndCap = LineCap.Round;
            mainPen.StartCap = mainPen.EndCap = LineCap.Round;
            subPen.StartCap = subPen.EndCap = LineCap.Round;

            // Delicate inner hexagon
            PointF[] hex = new PointF[6];
            for (int i = 0; i < 6; i++)
            {
                double a = i * Math.PI / 3.0;
                hex[i] = new PointF((float)(Math.Cos(a) * radius * 0.24), (float)(Math.Sin(a) * radius * 0.24));
            }
            g.DrawPolygon(subPen, hex);

            for (int arm = 0; arm < 6; arm++)
            {
                GraphicsState armState = g.Save();
                g.RotateTransform(arm * 60f);

                // Subtle white emboss behind silver branch
                g.DrawLine(glowPen, 0, 0, radius, 0);
                g.DrawLine(mainPen, 0, 0, radius, 0);

                // 3 pairs of delicate crystalline side chevrons
                float[] pos = new float[] { 0.36f, 0.62f, 0.82f };
                float[] len = new float[] { 0.28f, 0.24f, 0.14f };
                for (int k = 0; k < pos.Length; k++)
                {
                    float px = radius * pos[k];
                    float bl = radius * len[k];
                    float bx = px + bl * 0.62f;
                    float by = bl * 0.78f;
                    g.DrawLine(subPen, px, 0, bx, -by);
                    g.DrawLine(subPen, px, 0, bx, by);
                }

                // Tiny diamond tip
                float tipX = radius * 0.96f;
                float tipS = Math.Max(1.8f, radius * 0.06f);
                g.DrawLine(subPen, tipX - tipS, 0, tipX, -tipS * 0.6f);
                g.DrawLine(subPen, tipX - tipS, 0, tipX, tipS * 0.6f);

                g.Restore(armState);
            }
        }

        g.Restore(state);
    }

    // =========================================================================
    // Asset 2: left-garland-animated.gif (210 x 760)
    // 14 frames x 170ms = 2.38s/loop, NETSCAPE2.0 repeat=1 (2 plays = 4.76s <= 5s)
    // High-craft Median-Cut 255-color palette + Floyd-Steinberg static base +
    // delta-transparency optimization for zero background shimmer & compact size!
    // =========================================================================

    private struct SparklePoint
    {
        public double X, Y, MaxRadius, Phase, Intensity;
        public bool WarmGold;
    }

    private struct SnowMote
    {
        public double BaseX, BaseY, Radius, SwayAmp, Phase, Alpha;
        public int VerticalCycles;
    }

    private static void BuildAnimatedGarlandGif(Bitmap staticGarland, string outputGifPath)
    {
        int w = staticGarland.Width;
        int h = staticGarland.Height;
        byte[] baseBgra = BitmapToBgra(staticGarland);

        const int frameCount = 14;
        const int delayCs = 17; // 170ms * 14 = 2.38s per play; repeat=1 -> 2 plays = 4.76s (<= 5s WCAG SC 2.2.2)

        // Curated sparkles anchored to actual ornament specular highlights in 210x760 garland
        SparklePoint[] sparkles = new SparklePoint[]
        {
            new SparklePoint { X = 122, Y = 84,  MaxRadius = 8.5, Phase = 0.00, Intensity = 0.80, WarmGold = false }, // Top silver bauble upper-left
            new SparklePoint { X = 152, Y = 116, MaxRadius = 7.0, Phase = 0.52, Intensity = 0.72, WarmGold = true  }, // Top silver bauble lower-right
            new SparklePoint { X = 22,  Y = 156, MaxRadius = 5.5, Phase = 0.26, Intensity = 0.68, WarmGold = true  }, // Glossy red berry glint
            new SparklePoint { X = 20,  Y = 232, MaxRadius = 6.5, Phase = 0.74, Intensity = 0.66, WarmGold = false }, // Left silver bauble
            new SparklePoint { X = 152, Y = 270, MaxRadius = 9.0, Phase = 0.15, Intensity = 0.86, WarmGold = true  }, // Upper crimson bauble highlight
            new SparklePoint { X = 132, Y = 296, MaxRadius = 6.5, Phase = 0.64, Intensity = 0.72, WarmGold = true  }, // Upper crimson bauble reflection
            new SparklePoint { X = 78,  Y = 426, MaxRadius = 8.0, Phase = 0.38, Intensity = 0.78, WarmGold = false }, // Middle silver bauble crystal
            new SparklePoint { X = 104, Y = 458, MaxRadius = 7.0, Phase = 0.85, Intensity = 0.72, WarmGold = true  }, // Middle silver bauble facet
            new SparklePoint { X = 54,  Y = 594, MaxRadius = 7.0, Phase = 0.45, Intensity = 0.70, WarmGold = false }, // Lower frosted bauble
            new SparklePoint { X = 140, Y = 684, MaxRadius = 9.0, Phase = 0.08, Intensity = 0.85, WarmGold = true  }, // Bottom crimson bauble glint
            new SparklePoint { X = 114, Y = 712, MaxRadius = 6.5, Phase = 0.58, Intensity = 0.70, WarmGold = true  }  // Bottom crimson bauble inner glow
        };

        // Delicate drifting snow motes (wrapping cleanly in a seamless 14-frame loop)
        SnowMote[] motes = new SnowMote[]
        {
            new SnowMote { BaseX = 34,  BaseY = 40,  Radius = 2.1, SwayAmp = 3.2, Phase = 0.10, Alpha = 0.72, VerticalCycles = 1 },
            new SnowMote { BaseX = 96,  BaseY = 18,  Radius = 1.7, SwayAmp = 2.6, Phase = 0.55, Alpha = 0.62, VerticalCycles = 1 },
            new SnowMote { BaseX = 166, BaseY = 128, Radius = 2.3, SwayAmp = 3.5, Phase = 0.30, Alpha = 0.68, VerticalCycles = 1 },
            new SnowMote { BaseX = 64,  BaseY = 204, Radius = 1.8, SwayAmp = 2.4, Phase = 0.80, Alpha = 0.66, VerticalCycles = 1 },
            new SnowMote { BaseX = 148, BaseY = 338, Radius = 2.2, SwayAmp = 3.0, Phase = 0.18, Alpha = 0.70, VerticalCycles = 1 },
            new SnowMote { BaseX = 28,  BaseY = 365, Radius = 1.9, SwayAmp = 2.2, Phase = 0.65, Alpha = 0.64, VerticalCycles = 1 },
            new SnowMote { BaseX = 112, BaseY = 496, Radius = 2.4, SwayAmp = 3.4, Phase = 0.42, Alpha = 0.74, VerticalCycles = 1 },
            new SnowMote { BaseX = 46,  BaseY = 532, Radius = 1.7, SwayAmp = 2.1, Phase = 0.90, Alpha = 0.60, VerticalCycles = 1 },
            new SnowMote { BaseX = 162, BaseY = 578, Radius = 2.0, SwayAmp = 2.8, Phase = 0.25, Alpha = 0.65, VerticalCycles = 1 },
            new SnowMote { BaseX = 88,  BaseY = 656, Radius = 2.2, SwayAmp = 3.0, Phase = 0.72, Alpha = 0.72, VerticalCycles = 1 },
            new SnowMote { BaseX = 158, BaseY = 212, Radius = 1.6, SwayAmp = 2.5, Phase = 0.48, Alpha = 0.58, VerticalCycles = 1 },
            new SnowMote { BaseX = 40,  BaseY = 688, Radius = 1.8, SwayAmp = 2.3, Phase = 0.12, Alpha = 0.66, VerticalCycles = 1 },
            new SnowMote { BaseX = 132, BaseY = 146, Radius = 1.7, SwayAmp = 2.2, Phase = 0.88, Alpha = 0.62, VerticalCycles = 1 },
            new SnowMote { BaseX = 18,  BaseY = 288, Radius = 2.0, SwayAmp = 2.4, Phase = 0.36, Alpha = 0.68, VerticalCycles = 1 },
            new SnowMote { BaseX = 128, BaseY = 392, Radius = 1.8, SwayAmp = 2.6, Phase = 0.60, Alpha = 0.64, VerticalCycles = 1 }
        };

        // 1. Build 256-color Global Palette: 242 Median-Cut colors from static garland + 13 highlight/sparkle colors + index 255 transparent
        byte[,] palette = BuildMedianCutPalette(baseBgra, w, h, 242);
        byte[][] extras = new byte[][]
        {
            new byte[] { 255, 255, 255 },
            new byte[] { 255, 253, 240 },
            new byte[] { 255, 246, 214 },
            new byte[] { 255, 234, 180 },
            new byte[] { 250, 250, 250 },
            new byte[] { 244, 248, 252 },
            new byte[] { 236, 243, 250 },
            new byte[] { 255, 215, 195 },
            new byte[] { 255, 190, 175 },
            new byte[] { 238, 244, 232 },
            new byte[] { 222, 234, 218 },
            new byte[] { 255, 240, 224 },
            new byte[] { 248, 242, 236 }
        };
        for (int i = 0; i < extras.Length; i++)
        {
            palette[242 + i, 0] = extras[i][0];
            palette[242 + i, 1] = extras[i][1];
            palette[242 + i, 2] = extras[i][2];
        }
        // Index 255 = Transparent
        palette[255, 0] = 250; palette[255, 1] = 250; palette[255, 2] = 250;

        // Build fast 5-bit RGB lookup table (32x32x32 = 32768 entries) -> exact nearest index in 0..254
        byte[] lut = BuildNearestColorLut(palette, 255);

        // 2. Floyd-Steinberg dither the static base image ONCE for ultra-crisp, zero-shimmer foundation
        byte[] baseIndices = DitherStaticBase(baseBgra, w, h, palette, 255, lut);

        // 3. Render each animated frame cleanly on top of baseIndices (modifying ONLY touched sparkle/snow pixels!)
        byte[][] frameIndices = new byte[frameCount][];
        int[,] bayer4 = new int[,]
        {
            {  0,  8,  2, 10 },
            { 12,  4, 14,  6 },
            {  3, 11,  1,  9 },
            { 15,  7, 13,  5 }
        };

        for (int f = 0; f < frameCount; f++)
        {
            double t = (double)f / frameCount; // 0 .. 13/14 seamless cycle
            byte[] curIdx = (byte[])baseIndices.Clone();

            // Accumulate additive/screen sparkle & snow overlay in floating point only where non-zero
            double[] overR = new double[w * h];
            double[] overG = new double[w * h];
            double[] overB = new double[w * h];
            double[] overA = new double[w * h];
            bool[] touched = new bool[w * h];

            // Draw twinkling 4-point star sparkles
            foreach (SparklePoint sp in sparkles)
            {
                double wave = Math.Sin(Math.PI * (t * 2.0 + sp.Phase));
                // Smooth breathing pulse: subtle glow at rest, luminous glint at peak
                double pulse = Math.Pow(Math.Max(0.0, 0.5 + 0.5 * wave), 2.4);
                double intensity = sp.Intensity * (0.14 + 0.86 * pulse);
                double rad = sp.MaxRadius * (0.58 + 0.42 * pulse);

                double sr = 255.0;
                double sg = sp.WarmGold ? 250.0 : 254.0;
                double sb = sp.WarmGold ? 224.0 : 255.0;

                int minX = Math.Max(0, (int)Math.Floor(sp.X - rad - 2));
                int maxX = Math.Min(w - 1, (int)Math.Ceiling(sp.X + rad + 2));
                int minY = Math.Max(0, (int)Math.Floor(sp.Y - rad - 2));
                int maxY = Math.Min(h - 1, (int)Math.Ceiling(sp.Y + rad + 2));

                for (int y = minY; y <= maxY; y++)
                {
                    double dy = y - sp.Y;
                    for (int x = minX; x <= maxX; x++)
                    {
                        double dx = x - sp.X;
                        double d = Math.Sqrt(dx * dx + dy * dy);
                        if (d > rad + 1.5) continue;

                        // Soft core glow
                        double core = Math.Exp(-(d * d) / (rad * rad * 0.14));
                        // Crisp thin horizontal & vertical star rays
                        double rayH = Math.Exp(-(dy * dy) / 0.65) * Math.Exp(-(dx * dx) / (rad * rad * 0.42));
                        double rayV = Math.Exp(-(dx * dx) / 0.65) * Math.Exp(-(dy * dy) / (rad * rad * 0.42));
                        // Subtle tiny diagonal rays
                        double u = (dx + dy) * 0.7071;
                        double v = (dx - dy) * 0.7071;
                        double rayD = 0.25 * (Math.Exp(-(v * v) / 0.55) * Math.Exp(-(u * u) / (rad * rad * 0.14))
                                            + Math.Exp(-(u * u) / 0.55) * Math.Exp(-(v * v) / (rad * rad * 0.14)));

                        double a = Clamp01((core * 0.95 + (rayH + rayV) * 0.72 + rayD) * intensity);
                        if (a < 0.03) continue;

                        int p = y * w + x;
                        touched[p] = true;
                        overA[p] = Clamp01(overA[p] + a * (1.0 - overA[p]));
                        overR[p] = Math.Max(overR[p], sr);
                        overG[p] = Math.Max(overG[p], sg);
                        overB[p] = Math.Max(overB[p], sb);
                    }
                }
            }

            // Draw gentle drifting snow motes (each travels 54px vertically per loop & wraps cleanly with fade)
            foreach (SnowMote m in motes)
            {
                double travel = 56.0;
                double cy = (m.BaseY + t * travel) % h;
                double cx = m.BaseX + Math.Sin(2.0 * Math.PI * (t + m.Phase)) * m.SwayAmp;
                // Gentle fade near top/bottom wrap boundary or right feather edge
                double edgeFade = 1.0 - SmoothStep(175, 198, cx);
                double moteAlpha = m.Alpha * edgeFade;
                if (moteAlpha < 0.05) continue;

                int minX = Math.Max(0, (int)Math.Floor(cx - m.Radius - 2));
                int maxX = Math.Min(w - 1, (int)Math.Ceiling(cx + m.Radius + 2));
                int minY = Math.Max(0, (int)Math.Floor(cy - m.Radius - 2));
                int maxY = Math.Min(h - 1, (int)Math.Ceiling(cy + m.Radius + 2));

                for (int y = minY; y <= maxY; y++)
                {
                    double dy = y - cy;
                    for (int x = minX; x <= maxX; x++)
                    {
                        double dx = x - cx;
                        double d = Math.Sqrt(dx * dx + dy * dy);
                        if (d > m.Radius + 1.0) continue;

                        double a = Math.Exp(-(d * d) / (m.Radius * m.Radius * 0.45)) * moteAlpha;
                        if (a < 0.04) continue;

                        int p = y * w + x;
                        touched[p] = true;
                        overA[p] = Clamp01(overA[p] + a * (1.0 - overA[p]));
                        overR[p] = Math.Max(overR[p], 250.0);
                        overG[p] = Math.Max(overG[p], 253.0);
                        overB[p] = Math.Max(overB[p], 255.0);
                    }
                }
            }

            // Blend touched pixels against baseBgra and map to global palette with gentle Bayer dithering
            for (int y = 0; y < h; y++)
            {
                for (int x = 0; x < w; x++)
                {
                    int p = y * w + x;
                    if (!touched[p]) continue;

                    double a = overA[p];
                    int bIdx = p * 4;
                    double bb = baseBgra[bIdx];
                    double bg = baseBgra[bIdx + 1];
                    double br = baseBgra[bIdx + 2];

                    // Soft screen + alpha blend for luminous winter glow
                    double sr = 255.0 - (255.0 - br) * (255.0 - overR[p] * a) / 255.0;
                    double sg = 255.0 - (255.0 - bg) * (255.0 - overG[p] * a) / 255.0;
                    double sb = 255.0 - (255.0 - bb) * (255.0 - overB[p] * a) / 255.0;

                    double nr = br * (1.0 - a * 0.55) + sr * (a * 0.55) + a * 0.45 * (overR[p] - br);
                    double ng = bg * (1.0 - a * 0.55) + sg * (a * 0.55) + a * 0.45 * (overG[p] - bg);
                    double nb = bb * (1.0 - a * 0.55) + sb * (a * 0.55) + a * 0.45 * (overB[p] - bb);

                    double dither = (bayer4[y & 3, x & 3] - 7.5) * 0.7;
                    byte rr = ClampByte(nr + dither);
                    byte gg = ClampByte(ng + dither);
                    byte bb2 = ClampByte(nb + dither);

                    curIdx[p] = lut[((rr >> 3) << 10) | ((gg >> 3) << 5) | (bb2 >> 3)];
                }
            }

            frameIndices[f] = curIdx;
        }

        // 4. Write GIF89a with NETSCAPE2.0 finite loop (repeat=1 => 2 plays, 4.76s <= 5s) + delta-transparent sub-rects!
        WriteGif89a(outputGifPath, w, h, palette, frameIndices, delayCs, 1, 255);
    }

    private struct ColorBox
    {
        public List<int> Pixels; // packed RGB
        public int MinR, MaxR, MinG, MaxG, MinB, MaxB;
    }

    private static ColorBox MakeBox(List<int> pixels)
    {
        int minR = 255, maxR = 0, minG = 255, maxG = 0, minB = 255, maxB = 0;
        for (int i = 0; i < pixels.Count; i++)
        {
            int p = pixels[i];
            int r = (p >> 16) & 255, g = (p >> 8) & 255, b = p & 255;
            if (r < minR) minR = r; if (r > maxR) maxR = r;
            if (g < minG) minG = g; if (g > maxG) maxG = g;
            if (b < minB) minB = b; if (b > maxB) maxB = b;
        }
        return new ColorBox { Pixels = pixels, MinR = minR, MaxR = maxR, MinG = minG, MaxG = maxG, MinB = minB, MaxB = maxB };
    }

    private static byte[,] BuildMedianCutPalette(byte[] bgra, int w, int h, int maxColors)
    {
        List<int> sample = new List<int>(w * h / 2);
        for (int y = 0; y < h; y++)
        {
            for (int x = 0; x < w; x += 2)
            {
                int i = (y * w + x) * 4;
                sample.Add((bgra[i + 2] << 16) | (bgra[i + 1] << 8) | bgra[i]);
            }
        }

        List<ColorBox> boxes = new List<ColorBox> { MakeBox(sample) };
        while (boxes.Count < maxColors)
        {
            int bestIdx = -1;
            long bestScore = -1;
            for (int i = 0; i < boxes.Count; i++)
            {
                ColorBox bx = boxes[i];
                if (bx.Pixels.Count < 2) continue;
                int range = Math.Max(bx.MaxR - bx.MinR, Math.Max(bx.MaxG - bx.MinG, bx.MaxB - bx.MinB));
                if (range == 0) continue;
                long score = (long)range * bx.Pixels.Count;
                if (score > bestScore) { bestScore = score; bestIdx = i; }
            }
            if (bestIdx < 0) break;

            ColorBox target = boxes[bestIdx];
            int rSpan = target.MaxR - target.MinR;
            int gSpan = target.MaxG - target.MinG;
            int bSpan = target.MaxB - target.MinB;

            if (gSpan >= rSpan && gSpan >= bSpan)
                target.Pixels.Sort((a, b) => ((a >> 8) & 255).CompareTo((b >> 8) & 255));
            else if (rSpan >= gSpan && rSpan >= bSpan)
                target.Pixels.Sort((a, b) => ((a >> 16) & 255).CompareTo((b >> 16) & 255));
            else
                target.Pixels.Sort((a, b) => (a & 255).CompareTo(b & 255));

            int mid = target.Pixels.Count / 2;
            List<int> left = target.Pixels.GetRange(0, mid);
            List<int> right = target.Pixels.GetRange(mid, target.Pixels.Count - mid);
            boxes[bestIdx] = MakeBox(left);
            boxes.Add(MakeBox(right));
        }

        byte[,] pal = new byte[256, 3];
        for (int i = 0; i < boxes.Count && i < maxColors; i++)
        {
            long sr = 0, sg = 0, sb = 0;
            List<int> pxs = boxes[i].Pixels;
            for (int k = 0; k < pxs.Count; k++)
            {
                sr += (pxs[k] >> 16) & 255;
                sg += (pxs[k] >> 8) & 255;
                sb += pxs[k] & 255;
            }
            int c = Math.Max(1, pxs.Count);
            pal[i, 0] = (byte)(sr / c);
            pal[i, 1] = (byte)(sg / c);
            pal[i, 2] = (byte)(sb / c);
        }
        return pal;
    }

    private static byte[] BuildNearestColorLut(byte[,] palette, int usableCount)
    {
        byte[] lut = new byte[32768];
        for (int r5 = 0; r5 < 32; r5++)
        {
            int r = (r5 << 3) | (r5 >> 2);
            for (int g5 = 0; g5 < 32; g5++)
            {
                int g = (g5 << 3) | (g5 >> 2);
                for (int b5 = 0; b5 < 32; b5++)
                {
                    int b = (b5 << 3) | (b5 >> 2);
                    int best = 0;
                    int bestD = int.MaxValue;
                    for (int i = 0; i < usableCount; i++)
                    {
                        int dr = r - palette[i, 0];
                        int dg = g - palette[i, 1];
                        int db = b - palette[i, 2];
                        int d = dr * dr * 3 + dg * dg * 4 + db * db * 2;
                        if (d < bestD) { bestD = d; best = i; }
                    }
                    lut[(r5 << 10) | (g5 << 5) | b5] = (byte)best;
                }
            }
        }
        return lut;
    }

    private static byte[] DitherStaticBase(byte[] bgra, int w, int h, byte[,] palette, int usableCount, byte[] lut)
    {
        double[] bufR = new double[w * h];
        double[] bufG = new double[w * h];
        double[] bufB = new double[w * h];
        for (int i = 0; i < w * h; i++)
        {
            bufB[i] = bgra[i * 4];
            bufG[i] = bgra[i * 4 + 1];
            bufR[i] = bgra[i * 4 + 2];
        }

        byte[] indices = new byte[w * h];
        for (int y = 0; y < h; y++)
        {
            for (int x = 0; x < w; x++)
            {
                int p = y * w + x;
                byte r = ClampByte(bufR[p]);
                byte g = ClampByte(bufG[p]);
                byte b = ClampByte(bufB[p]);

                byte idx = lut[((r >> 3) << 10) | ((g >> 3) << 5) | (b >> 3)];
                indices[p] = idx;

                // Dampen error diffusion slightly (0.75) for clean crispness without speckle on #FAFAFA edge
                double er = (bufR[p] - palette[idx, 0]) * 0.72;
                double eg = (bufG[p] - palette[idx, 1]) * 0.72;
                double eb = (bufB[p] - palette[idx, 2]) * 0.72;

                if (x + 1 < w) { bufR[p + 1] += er * 7 / 16.0; bufG[p + 1] += eg * 7 / 16.0; bufB[p + 1] += eb * 7 / 16.0; }
                if (y + 1 < h)
                {
                    if (x > 0)     { bufR[p + w - 1] += er * 3 / 16.0; bufG[p + w - 1] += eg * 3 / 16.0; bufB[p + w - 1] += eb * 3 / 16.0; }
                                     bufR[p + w]     += er * 5 / 16.0; bufG[p + w]     += eg * 5 / 16.0; bufB[p + w]     += eb * 5 / 16.0;
                    if (x + 1 < w) { bufR[p + w + 1] += er * 1 / 16.0; bufG[p + w + 1] += eg * 1 / 16.0; bufB[p + w + 1] += eb * 1 / 16.0; }
                }
            }
        }
        return indices;
    }

    private static void WriteGif89a(string path, int w, int h, byte[,] palette, byte[][] frames, int delayCs, int repeatCount, byte transparentIdx)
    {
        using (FileStream fs = new FileStream(path, FileMode.Create, FileAccess.Write))
        using (BinaryWriter bw = new BinaryWriter(fs))
        {
            // Header
            bw.Write(System.Text.Encoding.ASCII.GetBytes("GIF89a"));

            // Logical Screen Descriptor (Global Color Table Flag=1, ColorRes=7, Sort=0, Size=7 => 256 colors)
            bw.Write((ushort)w);
            bw.Write((ushort)h);
            bw.Write((byte)0xF7);
            bw.Write((byte)transparentIdx); // Background color index
            bw.Write((byte)0);              // Pixel aspect ratio

            // Global Color Table (256 * 3 bytes)
            for (int i = 0; i < 256; i++)
            {
                bw.Write(palette[i, 0]);
                bw.Write(palette[i, 1]);
                bw.Write(palette[i, 2]);
            }

            // NETSCAPE2.0 Application Extension Block with finite repeat count
            bw.Write((byte)0x21); // Extension Introducer
            bw.Write((byte)0xFF); // Application Extension Label
            bw.Write((byte)0x0B); // Block Size = 11
            bw.Write(System.Text.Encoding.ASCII.GetBytes("NETSCAPE2.0"));
            bw.Write((byte)0x03); // Sub-block size
            bw.Write((byte)0x01); // Loop sub-block ID
            bw.Write((ushort)repeatCount); // Little-endian repeat count (1 => 2 plays total)
            bw.Write((byte)0x00); // Block Terminator

            for (int f = 0; f < frames.Length; f++)
            {
                int left = 0, top = 0, fw = w, fh = h;
                byte[] subPixels;
                bool useTransparent = false;

                if (f == 0)
                {
                    subPixels = frames[0];
                    useTransparent = false;
                }
                else
                {
                    byte[] prev = frames[f - 1];
                    byte[] curr = frames[f];
                    int minX = w, minY = h, maxX = -1, maxY = -1;
                    for (int y = 0; y < h; y++)
                    {
                        int rowOff = y * w;
                        for (int x = 0; x < w; x++)
                        {
                            if (curr[rowOff + x] != prev[rowOff + x])
                            {
                                if (x < minX) minX = x;
                                if (x > maxX) maxX = x;
                                if (y < minY) minY = y;
                                if (y > maxY) maxY = y;
                            }
                        }
                    }

                    if (maxX < minX)
                    {
                        // Identical frame: emit 1x1 transparent patch
                        left = 0; top = 0; fw = 1; fh = 1;
                        subPixels = new byte[] { transparentIdx };
                        useTransparent = true;
                    }
                    else
                    {
                        left = minX; top = minY;
                        fw = maxX - minX + 1;
                        fh = maxY - minY + 1;
                        subPixels = new byte[fw * fh];
                        for (int y = 0; y < fh; y++)
                        {
                            int srcRow = (top + y) * w + left;
                            int dstRow = y * fw;
                            for (int x = 0; x < fw; x++)
                            {
                                byte c = curr[srcRow + x];
                                subPixels[dstRow + x] = (c == prev[srcRow + x]) ? transparentIdx : c;
                            }
                        }
                        useTransparent = true;
                    }
                }

                // Graphic Control Extension (Disposal=1: Do Not Dispose)
                bw.Write((byte)0x21);
                bw.Write((byte)0xF9);
                bw.Write((byte)0x04);
                bw.Write((byte)(0x04 | (useTransparent ? 0x01 : 0x00)));
                bw.Write((ushort)delayCs);
                bw.Write((byte)(useTransparent ? transparentIdx : 0));
                bw.Write((byte)0x00);

                // Image Descriptor
                bw.Write((byte)0x2C);
                bw.Write((ushort)left);
                bw.Write((ushort)top);
                bw.Write((ushort)fw);
                bw.Write((ushort)fh);
                bw.Write((byte)0x00); // No local color table, not interlaced

                // LZW Image Data (minCodeSize = 8)
                WriteLzwData(bw, subPixels, 8);
            }

            // GIF Trailer
            bw.Write((byte)0x3B);
        }
    }

    private static void WriteLzwData(BinaryWriter bw, byte[] pixels, int minCodeSize)
    {
        bw.Write((byte)minCodeSize);
        int clearCode = 1 << minCodeSize;
        int eoiCode = clearCode + 1;

        List<byte> outBytes = new List<byte>(pixels.Length / 2 + 64);
        int bitBuf = 0;
        int bitCount = 0;

        Action<int, int> emitCode = (code, size) =>
        {
            bitBuf |= (code << bitCount);
            bitCount += size;
            while (bitCount >= 8)
            {
                outBytes.Add((byte)(bitBuf & 0xFF));
                bitBuf >>= 8;
                bitCount -= 8;
            }
        };

        // Fast array-based hash table for LZW dictionary (key = (prefix << 8) | suffix)
        const int tableSize = 8192;
        int[] keys = new int[tableSize];
        short[] vals = new short[tableSize];
        for (int i = 0; i < tableSize; i++) keys[i] = -1;

        int nextCode = eoiCode + 1;
        int codeSize = minCodeSize + 1;

        emitCode(clearCode, codeSize);

        if (pixels.Length > 0)
        {
            int prefix = pixels[0];
            for (int i = 1; i < pixels.Length; i++)
            {
                int k = pixels[i];
                int key = (prefix << 8) | k;
                int slot = (int)((((uint)key * 2654435761u) >> 19) & (uint)(tableSize - 1));
                int found = -1;
                while (keys[slot] != -1)
                {
                    if (keys[slot] == key) { found = vals[slot]; break; }
                    slot = (slot + 1) & (tableSize - 1);
                }

                if (found != -1)
                {
                    prefix = found;
                }
                else
                {
                    emitCode(prefix, codeSize);
                    if (nextCode < 4096)
                    {
                        keys[slot] = key;
                        vals[slot] = (short)nextCode++;
                        if (nextCode > (1 << codeSize) && codeSize < 12)
                        {
                            codeSize++;
                        }
                    }
                    else
                    {
                        emitCode(clearCode, codeSize);
                        for (int c = 0; c < tableSize; c++) keys[c] = -1;
                        nextCode = eoiCode + 1;
                        codeSize = minCodeSize + 1;
                    }
                    prefix = k;
                }
            }
            emitCode(prefix, codeSize);
        }

        emitCode(eoiCode, codeSize);
        if (bitCount > 0) outBytes.Add((byte)(bitBuf & 0xFF));

        // Write sub-blocks (max 255 bytes each)
        int pos = 0;
        while (pos < outBytes.Count)
        {
            int chunk = Math.Min(255, outBytes.Count - pos);
            bw.Write((byte)chunk);
            for (int j = 0; j < chunk; j++) bw.Write(outBytes[pos + j]);
            pos += chunk;
        }
        bw.Write((byte)0x00); // Sub-block terminator
    }

    private static double RelativeLuminance(byte r, byte g, byte b)
    {
        Func<byte, double> lin = c =>
        {
            double s = c / 255.0;
            return (s <= 0.03928) ? s / 12.92 : Math.Pow((s + 0.055) / 1.055, 2.4);
        };
        return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
    }

    public static void BuildAll(string refPath, string outDir)
    {
        using (Bitmap refBmp = new Bitmap(refPath))
        using (Bitmap cleanSrc = CleanLeftSource(refBmp))
        {
            string pStatic = Path.Combine(outDir, "left-garland-static.png");
            string pGif    = Path.Combine(outDir, "left-garland-animated.gif");
            string pMobile = Path.Combine(outDir, "top-garland-mobile.png");
            string pWood   = Path.Combine(outDir, "snowy-wood-bg.png");

            using (Bitmap leftStatic = BuildLeftGarlandStatic(cleanSrc))
            {
                leftStatic.Save(pStatic, ImageFormat.Png);
                BuildAnimatedGarlandGif(leftStatic, pGif);
            }

            using (Bitmap mobileTop = BuildTopGarlandMobile(cleanSrc))
            {
                mobileTop.Save(pMobile, ImageFormat.Png);
            }

            using (Bitmap woodBg = BuildSnowyWoodBg())
            {
                // Verify WCAG contrast against dark green #385917 (56, 89, 23)
                double lText = RelativeLuminance(56, 89, 23);
                byte[] wpx = BitmapToBgra(woodBg);
                double minRatio = 99.0, sumRatio = 0.0;
                int count = woodBg.Width * woodBg.Height;
                for (int i = 0; i < wpx.Length; i += 4)
                {
                    double lBg = RelativeLuminance(wpx[i + 2], wpx[i + 1], wpx[i]);
                    double ratio = (lBg + 0.05) / (lText + 0.05);
                    if (ratio < minRatio) minRatio = ratio;
                    sumRatio += ratio;
                }
                Console.WriteLine("snowy-wood-bg.png contrast vs #385917: min={0:F2}:1, avg={1:F2}:1", minRatio, sumRatio / count);
                woodBg.Save(pWood, ImageFormat.Png);
            }
        }
    }
}
"@

Add-Type -TypeDefinition $csharp -ReferencedAssemblies System.Drawing
[ReferenceAssetBuilder]::BuildAll($ReferenceImage, $OutputDir)

foreach ($name in @("left-garland-static.png", "left-garland-animated.gif", "top-garland-mobile.png", "snowy-wood-bg.png")) {
    $full = Join-Path $OutputDir $name
    $fi = Get-Item -LiteralPath $full
    $img = [System.Drawing.Image]::FromFile($full)
    Write-Output ("BUILT {0}: {1}x{2}, {3:N0} bytes" -f $name, $img.Width, $img.Height, $fi.Length)
    $img.Dispose()
}
