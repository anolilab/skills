# Visuals

Trend, news, meme, and carousel posts depend on the image. Describe it precisely in
the report, and build it when the user asks.

## What to use

- **Screenshots** of the news, the number, or the post the growth post borrows
  from. Crop to the part that matters; keep the source's name visible. Blur names
  of private people.
- **Charts** with one message, written as the chart title. Label the axes, give the
  source under the chart, and use the numbers from the source exactly.
- **Memes** from well-known templates. The text is the field's inside joke.
- **Photos of the author** at work beat stock photos for personal posts. Never use
  a stock photo as if it were the author's.
- Use an image only when the author has the right to: their own work, a licence that
  covers the use, or the owner's permission. Credit alone does not grant that right;
  keep any credit the licence asks for.

## Sizes

| Use | Size |
|---|---|
| LinkedIn or X image, square | 1200 by 1200 pixels |
| LinkedIn or Instagram image, portrait | 1080 by 1350 pixels |
| LinkedIn carousel slide | 1080 by 1350 pixels, exported as one PDF |
| Story, Reel, or TikTok cover | 1080 by 1920 pixels |

## Building images from HTML

Write each image or slide as a small HTML file with the project's colours and fonts
(from the site's CSS or the brand guide), then render it with Playwright:

```bash
npx playwright screenshot --viewport-size=1080,1350 slide-01.html slide-01.png
```

Join carousel slides into the PDF LinkedIn expects:

```bash
uvx img2pdf slide-*.png -o carousel.pdf
```

Open every rendered image and check it before handing it over: text cut off, low
contrast, typos, and numbers that differ from the source.

## Alt text

Give every image alt text in the report: what the image shows and the text in it,
in the post's language.
