"""Presentation · one way to write a map as an A1 landscape page with no margin (owner, 29 Nov 2026: "every map on A1, no frame, the map
over the whole page"). The image fills the 841 x 594 mm page edge to edge (it must have the page's proportions; 9933 x 7016 px is
300 dpi). Inside the PDF it is a JPEG at quality 82 without chroma subsampling: red lines and small type stay sharp and a sheet
of the drawn plan is about 23 MB (at quality 92 it is 32 MB with no visible gain).
Used by the A1 modes of the map scripts in this folder. Not part of the site or of the tests."""
import io
import img2pdf
from PIL import Image

A1_MM = (841, 594); A1_PX = (9933, 7016)


def save_a1(im, pdf_path, title=None, quality=82, preview=None):
    w, h = im.size
    assert abs(w / h - A1_MM[0] / A1_MM[1]) < 0.004, 'not the proportions of an A1 landscape page: %d x %d' % (w, h)
    buf = io.BytesIO(); im.convert('RGB').save(buf, 'JPEG', quality=quality, subsampling=0, dpi=(round(w / A1_MM[0] * 25.4),) * 2)
    page = (img2pdf.mm_to_pt(A1_MM[0]), img2pdf.mm_to_pt(A1_MM[1]))
    lay = img2pdf.get_layout_fun(pagesize=page, imgsize=((img2pdf.ImgSize.abs, page[0]), (img2pdf.ImgSize.abs, page[1])), fit=img2pdf.FitMode.exact)
    kw = dict(title=title) if title else {}
    open(pdf_path, 'wb').write(img2pdf.convert(buf.getvalue(), layout_fun=lay, **kw))
    if preview: im.convert('RGB').resize((2000, round(2000 * h / w)), Image.LANCZOS).save(preview, quality=88)
    return pdf_path
