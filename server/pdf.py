"""Private application PDF. Font files are obtained from the host, never bundled."""
from io import BytesIO
from pathlib import Path
import os
from xml.sax.saxutils import escape
from datetime import datetime, timezone, timedelta
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether

INK=colors.HexColor('#172a31'); MUTED=colors.HexColor('#62756d'); GREEN=colors.HexColor('#245b46'); PALE=colors.HexColor('#eef4ef'); LINE=colors.HexColor('#dbe5df')

def fonts():
    root=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    candidates=[(os.environ.get('PDF_FONT',''),os.environ.get('PDF_FONT_BOLD','')),('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),(str(root/'arial.ttf'),str(root/'arialbd.ttf')),('/System/Library/Fonts/Supplemental/Arial.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf')]
    for a,b in candidates:
        if a and b and Path(a).is_file() and Path(b).is_file():
            if 'ApplicationSans' not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont('ApplicationSans',a)); pdfmetrics.registerFont(TTFont('ApplicationBold',b))
            return 'ApplicationSans','ApplicationBold'
    # ReportLab ships Bitstream Vera, supporting Uzbek Latin. No font is copied into the project.
    import reportlab
    p=Path(reportlab.__file__).parent/'fonts'
    if 'ApplicationSans' not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont('ApplicationSans',str(p/'Vera.ttf'))); pdfmetrics.registerFont(TTFont('ApplicationBold',str(p/'VeraBd.ttf')))
    return 'ApplicationSans','ApplicationBold'

class PDFLayoutError(ValueError): pass

def build_pdf(data, receipt, submitted=None, verify_url=None):
    """A4, exactly one page. No truncation; reject content that cannot fit legibly."""
    from reportlab.pdfgen import canvas
    from reportlab.graphics.barcode.qr import QrCodeWidget
    from reportlab.graphics.shapes import Drawing
    from reportlab.graphics import renderPDF
    regular,bold=fonts(); out=BytesIO(); now=submitted or datetime.now(timezone(timedelta(hours=5)))
    w,h=A4; m=34; width=w-2*m; gap=22; col=(width-gap)/2
    navy=colors.HexColor('#142e25'); teal=colors.HexColor('#16744b'); gray=colors.HexColor('#526376'); pale=colors.HexColor('#edf5ef'); line=colors.HexColor('#dce5eb')
    c=canvas.Canvas(out,pagesize=A4); c.setTitle('Shogirdlik arizasi '+receipt); c.setAuthor('Shogirdlik qabul tizimi')
    def plain(v): return '\n'.join(' '.join(part.split()) for part in str(v or '—').splitlines()) or '—'
    def para(value,size,heading=False):
        return Paragraph(escape(plain(value)).replace('\n','<br/>'),ParagraphStyle('v',fontName=bold if heading else regular,fontSize=size,leading=size*1.28,textColor=navy,splitLongWords=True))
    groups=[('01 / O‘QUVCHI', [('Ism va familiya',data['firstName']+' '+data['lastName']),('Tug‘ilgan sana','.'.join(reversed(data['birthDate'].split('-')))),('Sinf',data['grade']),('Telefon',data.get('studentPhone'))]),('02 / OTA-ONA YOKI VASIY',[('Ism va familiya',data['parentFirst']+' '+data['parentLast']),('Kimligi',data['parentRelation']),('Majburiy telefon',data['parentPhone'])])]
    details=[('Qiziqishlar',', '.join(data['interests']) or '—'),('Boshqa qiziqishlar',data['otherInterests']),('Bilim va ko‘nikmalar',data['skills']),('Sevimli fanlar',data['subjects']),('Kurs va to‘garaklar',data['clubs'])]
    # Measure using the exact same paragraphs as the draw pass.
    def textblock(value,size,x,y,ww,draw=False,heading=False):
        p=para(value,size,heading); _,hh=p.wrap(ww,10000)
        if draw:p.drawOn(c,x,y-hh)
        return y-hh
    def section(title,x,y,ww,draw):
        if draw:
            c.setFillColor(teal); c.setFont(bold,9); c.drawString(x,y-10,title);c.setStrokeColor(line);c.line(x,y-17,x+ww,y-17)
        return y-22
    def field(label,value,x,y,ww,size,draw):
        if draw:c.setFillColor(gray);c.setFont(regular,8);c.drawString(x,y-8,label)
        return textblock(value,size,x,y-11,ww,draw)-4
    def layout(size,draw=False):
        y=h-136
        ys=[]
        for i,(title,fields) in enumerate(groups):
            x=m+i*(col+gap); yy=section(title,x,y,col,draw)
            for label,value in fields: yy=field(label,value,x,yy,col,size,draw)
            ys.append(yy)
        y=min(ys)-2; y=section('03 / QIZIQISH VA TAJRIBA',m,y,width,draw)
        for label,value in details:
            if draw:c.setFont(regular,8);c.setFillColor(gray);c.drawString(m,y-9,label)
            y=textblock(value,size,m+132,y,width-132,draw)-4
        y=section('04 / O‘ZIM HAQIMDA INSHO',m,y-1,width,draw)
        y=textblock(data['essay'],size,m,y,width,draw)-8
        return y
    size=10.3
    while layout(size)<105 and size>8.5: size=round(size-.2,2)
    if layout(size)<105: raise PDFLayoutError('Matn bitta sahifaga sig‘madi. Insho yoki boshqa uzun javoblarni qisqartiring.')
    c.setFillColor(navy); c.rect(0,h-122,w,122,fill=1,stroke=0)
    c.setFillColor(colors.HexColor('#b2f3c7'));c.setFont(bold,9);c.drawString(m,h-28,'SHOGIRDLIK  /  QABUL 2026')
    c.setFillColor(colors.white);c.setFont(bold,22);c.drawString(m,h-55,'Shogirdlik uchun ariza')
    c.setFont(regular,9);c.drawString(m,h-73,'Muhammadiev Jahongirxon  •  Individual ta’lim')
    c.setFont(bold,10);c.drawString(m,h-94,receipt);c.setFont(regular,8.5);c.drawString(m,h-108,now.strftime('%d.%m.%Y  %H:%M')+' (UTC+5)  |  Imtihon uchun ariza')
    url=verify_url or 'http://localhost:8080/verify?code='+'0'*32
    qr=QrCodeWidget(url); x0,y0,x1,y1=qr.getBounds(); side=77; d=Drawing(side,side,transform=[side/(x1-x0),0,0,side/(y1-y0),0,0]);d.add(qr)
    c.setFillColor(colors.white);c.roundRect(w-m-84,h-104,84,84,6,fill=1,stroke=0);renderPDF.draw(d,c,w-m-80.5,h-100.5)
    c.linkURL(url,(w-m-84,h-104,w-m,h-20),relative=0);c.setFont(regular,7);c.drawRightString(w-m,h-114,'QR orqali tekshirish')
    layout(size,True)
    c.setFillColor(pale);c.roundRect(m,49,width,48,7,fill=1,stroke=0)
    c.setFillColor(teal);c.setFont(bold,8.5);c.drawString(m+10,84,'05 / TASDIQLAR')
    c.setFillColor(navy);c.setFont(regular,8);c.drawString(m+10,71,'Ota-ona roziligi: tasdiqlandi*  |  Qoidalar: qabul qilindi  |  PDF yuborish: rozilik berildi')
    c.setFillColor(gray);c.setFont(regular,7.4);c.drawString(m+10,59,'* Onlayn belgilangan, mustaqil tekshirilmagan. Ariza shogirdlikka qabul qilinganlik emas.')
    c.setStrokeColor(line);c.line(m,40,w-m,40);c.setFont(regular,8);c.setFillColor(gray);c.drawString(m,26,'MAXFIY  •  Faqat ustoz uchun');c.drawRightString(w-m,26,'t.me/matematika_029  |  1 / 1');c.setFont(regular,7);c.drawString(m,15,'Tekshiruv kodi: '+url.split('code=')[-1]);c.linkURL(url,(m,10,w-m,22),relative=0)
    c.showPage();c.save();return out.getvalue()
