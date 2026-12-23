import io
import json
import statistics
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

from PIL import Image, ImageOps


def read_gel(data):
    with Image.open(io.BytesIO(data), formats=["JPEG", "TIFF"]) as source:
        if source.width * source.height > 20000000:
            raise ValueError("Image exceeds 20 megapixels.")
        image = ImageOps.exif_transpose(source)
        if image.mode.startswith("I;16"):
            return image.convert("I")
        if image.mode in ("I", "F"):
            raise ValueError("Use an unsigned 8-bit or 16-bit gel.")
        return image.convert("L")


def measure(image, x, y, w, h):
    strip = max(1, h // 4)
    if min(w, h) < 2 or x < 0 or x+w > image.width or y < strip or y+h+strip > image.height:
        raise ValueError("Leave space above and below both boxes.")
    def pixels(top, bottom):
        return list(image.crop((x, top, x+w, bottom)).get_flattened_data())
    background = statistics.median(pixels(y-strip, y) + pixels(y+h, y+h+strip))
    return background * w * h - sum(pixels(y, y+h))


def compare(image, x, y, w, h, u, v):
    a = measure(image, x, y, w, h)
    b = measure(image, u, v, w, h)
    return [a, b, 100 * (b-a) / a if a > 0 and b >= 0 else None]


def normalize(image, boxes):
    """Alternating target and loading control, one pair per sample."""
    if not boxes or len(boxes) % 2:
        raise ValueError("Select both bands for every sample.")
    rows = []
    for i in range(0, len(boxes), 2):
        target, reference = (measure(image, *box) for box in boxes[i:i+2])
        if reference <= 0 or target < 0 or (i == 0 and target == 0):
            raise ValueError(f"Check sample {i//2+1}. Reference and baseline must be positive. Check background strips.")
        ratio = target / reference
        if i == 0:
            baseline = ratio
        rows.append([target, reference, ratio, ratio / baseline])
    return rows


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path not in ("/", "/multi"):
            return self.send_error(404)
        self.reply(Path(__file__).with_name("multi.html" if self.path == "/multi" else "index.html").read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 40000000:
                raise ValueError("Choose a file up to 40 MB.")
            image = read_gel(self.rfile.read(size))
            if self.path == "/preview":
                if image.mode == "I":
                    image = image.point(lambda p: p / 257).convert("L")
                buf = io.BytesIO()
                image.save(buf, format="PNG")
                return self.reply(buf.getvalue(), "image/png")
            params = parse_qs(urlsplit(self.path).query)
            boxes = [list(map(int, box.split(","))) for box in params["box"]]
            if urlsplit(self.path).path == "/normalize":
                result = normalize(image, boxes)
            else:
                result = compare(image, *boxes[0])
            self.reply(json.dumps(result).encode(), "application/json")
        except ValueError as error:
            self.reply(str(error).encode(), "text/plain", 400)
        except (OSError, KeyError, TypeError, SyntaxError, Image.DecompressionBombError):
            self.reply(b"Choose a valid JPEG or TIFF.", "text/plain", 400)


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
