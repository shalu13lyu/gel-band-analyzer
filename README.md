# Gel Band Analyzer

For Day 8 of my Python course, I want to compare the staining intensity of two protein bands on the same gel. The app should run locally, accept JPG and TIFF images, let me draw an orange reference box and place a matching purple box, then report both intensities and the percentage difference.

## Run locally

Install Python 3.10 or newer. Open a terminal in this folder and run

```sh
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8000 in your browser. Stop the server with Ctrl+C. On Windows you can replace python with py.

## Try it

1. Upload sample.tif. Draw a rectangle around the left band, leaving a little space. Try dragging from (60, 65) to (180, 105) in image pixels.
2. Click the center of the right band to place the purple box. Click again to reposition it. The dashed strips above and below each box must contain clear gel.
3. Expect 40% stronger if both bands are fully inside the boxes and the strips are clear. Reset to start again.

Use an original unmarked image with dark bands on a light background. A box containing two bands measures their combined signal. Prefer lossless TIFF over JPEG. Only the first frame is read. Images stay on your computer.

## How it works

Python converts the image to grayscale, preserving unsigned 16-bit grayscale TIFF values. The screen preview is 8-bit. Background is the median pixel value in the two adjacent strips, each one quarter of the box height rounded down (minimum one pixel).

Integrated intensity = box area × (background − average pixel value inside the box), in arbitrary units.

Percentage difference = 100 × (purple − orange) / orange. Negative signals indicate possible background problems. The app skips the percentage for a nonpositive reference or a negative comparison. Weak references can produce unstable percentages.

This measures relative staining. Saturation, uneven lighting and different staining responses can distort the relationship to protein amount.

## Review

Run `python -m unittest` for calculation tests. Please try the sample using only these instructions, then try your own gel. Open a GitHub Issue with any unclear step, your expected result and what happened. Avoid posting confidential images.

## Development

I described the workflow in this README and used AI to generate the Python code and browser interface.

## Compare several treatments or strains

After starting the app, select **Compare multiple samples with reference proteins** or open http://127.0.0.1:8000/multi.

1. Upload one gel. Use lanes.tif for a three-sample demonstration.
2. Start with the control lane. Draw a tight rectangle around the upper left target band. Click the center of the lower left reference band. All subsequent boxes match the first in size.
3. Repeat with the middle and right lanes, clicking the upper then lower band in each. Keep dashed background strips free of other bands. Undo removes the last box. Reset clears the analysis.
4. Edit the sample names to label your treatments or strains. Download the graph as a PNG before leaving the page.

Each lane's corrected target intensity is divided by its own corrected reference intensity. This ratio is divided by the first lane's ratio. The demo gives 1×, 1.5× and 0.5× (50% higher and 50% lower than control). Use a stable reference protein across samples. A zero or negative reference cannot be used. A very faint reference can make ratios unreliable. The chart shows individual lanes without replicate averaging or statistical tests.
