from io import BytesIO

import qrcode


def build_qr_png(data: str) -> bytes:
    image = qrcode.make(data)
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()

