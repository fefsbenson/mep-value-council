# -*- coding: utf-8 -*-
# ====================================================================
#  TEMPLATE BASE - PROPOSTA TECNICA COMERCIAL (Padrao v1, 4 paginas)
#  Cores, fontes, logo, empresa, responsavel e contato vem da marca do
#  pacote (scripts/marca.py). Copie para a pasta do projeto e ajuste a
#  chamada gerar() no fim. Implementa a Lei do Espacamento (sec_hdr
#  desce de y) e os anti-padroes. Proposta nova sai no Padrao v2
#  (proposta_v2_referencia.py); este fica como estrutura de 4 paginas.
# ====================================================================
import os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth, registerFontFamily
import datetime

# ---------------------------------------------------------------- marca (scripts/marca.py)
def _carregar_marca():
    """Acha a raiz do pacote subindo deste arquivo (e da pasta atual) até a pasta com config.yaml e
    scripts/marca.py; MVC_RAIZ força a raiz. Devolve a marca pronta para o reportlab."""
    cands = [os.environ["MVC_RAIZ"]] if os.environ.get("MVC_RAIZ") else []
    for d in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        while True:
            cands.append(d)
            if os.path.dirname(d) == d:
                break
            d = os.path.dirname(d)
    for d in cands:
        if os.path.isfile(os.path.join(d, "config.yaml")) and os.path.isfile(os.path.join(d, "scripts", "marca.py")):
            sys.path.insert(0, os.path.join(d, "scripts"))
            from marca import carregar
            try:
                return carregar()
            except FileNotFoundError as e:
                raise SystemExit(f"{e}\nRode antes: python scripts/marca.py conferir")
    raise SystemExit("raiz do pacote não encontrada (pasta com config.yaml e scripts/marca.py); "
                     "rode de dentro do pacote ou defina MVC_RAIZ")


M = _carregar_marca()


def _tom(chave, base, com, f):
    """Tom de apoio: o do marca.yaml (cores.<chave>) se vier; senão, `base` misturada com branco/preto na fração f."""
    if M["cores"].get(chave):
        return M["cor"][chave]
    a = M["cores"][base].lstrip("#"); b = com.lstrip("#")
    return colors.HexColor("#" + "".join(f"{round(int(a[i:i+2], 16) + (int(b[i:i+2], 16) - int(a[i:i+2], 16))*f):02X}"
                                         for i in (0, 2, 4)))


BRANCO, PRETO = "#FFFFFF", "#000000"
NAVY    = M["cor"]["primaria"]                        # primária
NAVY_DK = M["cor"]["primaria_escura"]                 # capa, headers
NAVY_MD = M["cor"]["primaria_media"]                  # boxes intermediários
SKY     = M["cor"]["acento"]                          # acento
SKY_LT  = M["cor"]["acento_claro"]                    # texto sobre o escuro
OFF     = M["cor"]["fundo"]                           # fundo páginas internas
G100    = _tom("zebra_v1", "primaria", BRANCO, 0.914) # zebra
G200    = _tom("borda", "primaria", BRANCO, 0.801)    # bordas
G400    = _tom("legenda", "primaria", BRANCO, 0.381)  # labels
G600    = _tom("corpo", "primaria_escura", BRANCO, 0.125)  # texto corpo
WHITE   = colors.white

F, FB, FT = M["fonte"]["texto"], M["fonte"]["negrito"], M["fonte"]["titulo"]
if F != "Helvetica":   # fonte da marca: <b> dentro de Paragraph usa o negrito dela
    registerFontFamily(F, normal=F, bold=FB, italic=F, boldItalic=FB)
EMPRESA = M["empresa"]
EMP     = M.get("nome_curto") or EMPRESA
TAGLINE = (M.get("descricao") or "").upper()
CONTATO = M["contato"].get("email") or M["contato"].get("site") or ""
CIDADE  = (M["contato"].get("cidade") or "").split("/")[0].strip()
RESP    = M["responsavel"]
LOGO    = M["logo"]["sobre_escuro"]

W, H   = A4
ML, MR = 22*mm, 22*mm
CW     = W - ML - MR
GAP    = 6*mm
NP     = 4

today  = datetime.date.today()
EMIS   = today.strftime("%d/%m/%Y")

def fmt(v):
    s = f"R$ {v:,.2f}".replace(",","X").replace(".",",").replace("X",".")
    return s

def bg(c,x,y,w,h,fill,sc=None,sw=0.5):
    c.setFillColor(fill)
    if sc: c.setStrokeColor(sc);c.setLineWidth(sw);c.rect(x,y,w,h,fill=1,stroke=1)
    else:  c.rect(x,y,w,h,fill=1,stroke=0)

def hl(c,x,y,w,col=G200,sw=0.5):
    c.setStrokeColor(col);c.setLineWidth(sw);c.line(x,y,x+w,y)

def t(c,x,y,s,font,sz,color):
    c.setFillColor(color);c.setFont(font,sz);c.drawString(x,y,s)

def ct(c,x,y,s,font,sz,color):
    c.setFillColor(color);c.setFont(font,sz);c.drawCentredString(x,y,s)

def rt(c,x,y,s,font,sz,color):
    c.setFillColor(color);c.setFont(font,sz);c.drawRightString(x,y,s)

def logo_img(c,x,y,w=36*mm):
    if not LOGO:   # marca sem logo: nome da empresa em texto
        sz=min(w/max(stringWidth(EMPRESA,FT,10),1)*10,w/2.8*0.8);t(c,x,y+0.15*sz,EMPRESA,FT,sz,WHITE);return
    img=ImageReader(LOGO);iw,ih=img.getSize()
    c.drawImage(LOGO,x,y,width=w,height=w*(ih/iw),mask='auto',preserveAspectRatio=True)

def page_hdr(c,lbl=""):
    bg(c,0,H-20*mm,W,20*mm,NAVY_DK)
    logo_img(c,ML,H-16*mm,w=38*mm)
    if lbl: rt(c,W-MR,H-9*mm,lbl,F,7.5,G400)

def footer(c,pg,num,np=NP):
    FH=13*mm;TY=FH/2-1*mm
    bg(c,0,0,W,FH,NAVY_DK);hl(c,0,FH,W,SKY,0.8)
    t(c,ML,TY,EMPRESA,F,6.5,G400)
    ct(c,W*0.38,TY,CONTATO,F,6.5,SKY_LT)
    ct(c,W*0.62,TY,num,F,6.5,SKY_LT)
    rt(c,W-MR,TY,f"Página {pg} / {np}",F,6.5,G400)

def sec_hdr(c,y,title,sub=None):
    bg(c,ML,y-7*mm,3,7*mm,SKY)
    t(c,ML+5*mm,y-5.5*mm,title.upper(),FT,12,NAVY_DK)
    if sub: t(c,ML+5*mm,y-9.5*mm,sub,F,7.5,G400)
    return y-(11*mm if sub else 9*mm)

def gerar(obra, num, valor, prazo_entrega, out_path, dest, cargo, cliente, dest_curto=None, autor=None):
    """dest/cargo/cliente: destinatario; autor: quem elaborou (padrao: o responsavel da marca)."""
    dest_curto = dest_curto or dest
    autor = autor or RESP.get("nome") or ""
    VALID = (today + datetime.timedelta(days=15)).strftime("%d/%m/%Y")
    val_fmt = fmt(valor)

    cv = canvas.Canvas(out_path, pagesize=A4)
    cv.setTitle(f"Proposta Técnica — {EMP} / {cliente} / {obra}")

    # ══ CAPA ════════════════════════════════════════════════
    DARK_Y = H*0.42
    bg(cv,0,DARK_Y,W,H-DARK_Y,NAVY_DK)
    bg(cv,0,0,W,DARK_Y,OFF)
    hl(cv,0,DARK_Y,W,SKY,1.5)

    for ox,oy,sz,sc in [(W*0.85,H*0.72,50,_tom('capa_v1_losango1','primaria',BRANCO,0.102)),
                        (W*0.85+8,H*0.72-8,72,_tom('capa_v1_losango2','primaria',BRANCO,0.009))]:
        cv.setStrokeColor(sc);cv.setLineWidth(1.2)
        cv.lines([(ox,oy+sz,ox+sz,oy),(ox+sz,oy,ox,oy-sz),(ox,oy-sz,ox-sz,oy),(ox-sz,oy,ox,oy+sz)])

    if LOGO:
        _img=ImageReader(LOGO);_iw,_ih=_img.getSize()
        LW=52*mm;LH=min(LW*(_ih/_iw),26*mm);LW=LH*(_iw/_ih);LY=H-12*mm-LH
        cv.drawImage(LOGO,ML,LY,width=LW,height=LH,mask='auto',preserveAspectRatio=True)
    else:
        LY=H-12*mm-52*mm/2.8;logo_img(cv,ML,LY,52*mm)

    TAG_Y=LY-7*mm
    t(cv,ML,TAG_Y,TAGLINE,F,7,SKY_LT)
    hl(cv,ML,TAG_Y-5*mm,CW,SKY,1)
    t(cv,ML,TAG_Y-13*mm,"PROPOSTA TÉCNICA COMERCIAL",FB,8,SKY)

    T1Y=TAG_Y-27*mm
    t(cv,ML,T1Y,"Levantamento de Materiais",FT,26,WHITE)
    t(cv,ML,T1Y-12*mm,"Elétrica  |  Hidráulica",FB,17,SKY_LT)
    t(cv,ML,T1Y-21*mm,f"Levantamento quantitativo completo — {obra}",F,9,G400)

    BOX_TOP=T1Y-33*mm;BOX_H=32*mm;BOX_Y=BOX_TOP-BOX_H
    bg(cv,ML,BOX_Y,CW,BOX_H,NAVY_MD)
    hl(cv,ML,BOX_TOP,CW,SKY,0.8);hl(cv,ML,BOX_Y,CW,SKY,0.8)
    bg(cv,ML,BOX_TOP-8*mm,CW,8*mm,NAVY_DK)
    t(cv,ML+5*mm,BOX_TOP-6*mm,"DESTINADO A",FB,6.5,SKY)
    t(cv,ML+5*mm,BOX_TOP-16*mm,dest,FB,14,WHITE)
    t(cv,ML+5*mm,BOX_TOP-21.5*mm,cargo,F,8.5,SKY_LT)
    hl(cv,ML+5*mm,BOX_TOP-25*mm,CW-10*mm,_tom('capa_v1_fio','primaria',BRANCO,0.061),0.5)
    t(cv,ML+5*mm,BOX_TOP-29.5*mm,obra,F,8,G400)

    META_MID=BOX_Y-8*mm
    for i,(lbl,val) in enumerate([("PROPOSTA",num),("EMISSÃO",EMIS),
                                    ("VÁLIDA ATÉ",VALID),("ELABORADO POR",autor)]):
        xi=ML+i*(CW/4)+3*mm
        t(cv,xi,META_MID+3*mm,lbl,FB,6,SKY)
        t(cv,xi,META_MID-4*mm,val,FB,7.5,WHITE)

    SY=DARK_Y-14*mm
    t(cv,ML,SY,"Sobre esta Proposta",FT,11,NAVY_DK)
    hl(cv,ML,SY-3*mm,28*mm,SKY,2)
    sobre=(f"A <b>{EMPRESA}</b> apresenta esta proposta técnica à <b>{cliente}</b> para a "
           f"realização do <b>Levantamento Quantitativo de Materiais</b> das disciplinas de <b>Elétrica</b> "
           f"e <b>Hidráulica</b> do empreendimento <b>{obra}</b>. O levantamento será elaborado com base "
           f"nos projetos executivos fornecidos pela {cliente}, com entrega prevista para "
           f"<b>{prazo_entrega}</b>.")
    st_s=ParagraphStyle('s',fontName=F,fontSize=9,textColor=G600,leading=14)
    p_s=Paragraph(sobre,st_s);_,ph_s=p_s.wrap(CW,9999);p_s.drawOn(cv,ML,SY-8*mm-ph_s)

    footer(cv,1,num);cv.showPage()

    # ══ PÁG 2 — ESCOPO ══════════════════════════════════════
    bg(cv,0,0,W,H,OFF)
    page_hdr(cv,f"{num}  |  {dest_curto}  |  {cliente} / {obra}")
    y=H-38*mm

    y=sec_hdr(cv,y,"Escopo do Serviço","O que será realizado nesta consultoria")
    y-=GAP

    itens=[
        ("01","Recebimento e Análise dos Projetos Executivos",
         f"Reunião de briefing com a equipe da {cliente}, recebimento dos projetos executivos em formato "
         "digital (PDF/DWG) das disciplinas de Elétrica e Hidráulica, e alinhamento de premissas "
         "e critérios de levantamento."),
        ("02","Levantamento Quantitativo — Elétrica",
         "Levantamento completo de materiais da disciplina elétrica: eletrodutos corrugados e rígidos, "
         "eletrocalhas, caixas de passagem, caixas de embutir, tomadas, interruptores, quadros de "
         "distribuição, luminárias, sensores, cabos e demais acessórios — organizados por pavimento."),
        ("03","Levantamento Quantitativo — Hidráulica",
         "Levantamento de tubulações e conexões de água fria, água quente, esgoto, pluvial e "
         "ventilação: tubos, conexões, registros, ralos, caixas sifonadas e demais componentes "
         "hidráulicos, organizados por pavimento e sistema."),
        ("04","Consolidação e Entrega",
         f"Organização dos quantitativos em planilha estruturada por disciplina e pavimento, com "
         f"lista de materiais consolidada (totais gerais) e memorial descritivo das premissas "
         f"adotadas. Entrega em formato PDF e Excel até <b>{prazo_entrega}</b>."),
    ]

    st_d=ParagraphStyle('d',fontName=F,fontSize=8,textColor=G600,leading=12.5)
    for num_i,title,desc in itens:
        p=Paragraph(desc,st_d);_,ph=p.wrap(CW-13*mm,9999)
        row_h=ph+13*mm
        cv.setFillColor(NAVY);cv.circle(ML+4*mm,y-3.5*mm,4*mm,fill=1,stroke=0)
        cv.setFillColor(WHITE);cv.setFont(FB,7)
        cv.drawCentredString(ML+4*mm,y-5*mm,num_i)
        t(cv,ML+11*mm,y-2*mm,title,FB,9.5,NAVY_DK)
        p.drawOn(cv,ML+11*mm,y-5*mm-ph)
        y-=row_h

    footer(cv,2,num);cv.showPage()

    # ══ PÁG 3 — ENTREGÁVEIS + INVESTIMENTO ══════════════════
    bg(cv,0,0,W,H,OFF)
    page_hdr(cv,f"{num}  |  {dest_curto}  |  {cliente} / {obra}")
    y=H-38*mm

    y=sec_hdr(cv,y,"Entregáveis","O que você receberá ao final")
    y-=GAP

    st_e=ParagraphStyle('e',fontName=F,fontSize=7.5,textColor=G600,leading=11.5)
    entregs=[
        ("01","Planilha de Levantamento por Disciplina e Pavimento (Excel + PDF)",
         "Arquivo estruturado com quantitativos de Elétrica e Hidráulica separados por pavimento."),
        ("02","Lista Consolidada de Materiais (Excel + PDF)",
         "Totalização geral com todos os itens agrupados por descrição e quantidades totais somadas."),
        ("03","Memorial Descritivo de Premissas",
         "Documento com critérios, premissas adotadas, normas de referência e exclusões do levantamento."),
    ]
    for num_e,title,desc in entregs:
        p=Paragraph(desc,st_e);_,ph=p.wrap(CW-14*mm,9999)
        DH=7*mm+ph+5*mm
        bg(cv,ML,y-DH,CW,DH,WHITE,G200,0.4);bg(cv,ML,y-DH,3,DH,SKY)
        t(cv,ML+7*mm,y-6*mm,f"[{num_e}]  {title}",FB,9,NAVY_DK)
        p.drawOn(cv,ML+7*mm,y-7*mm-ph)
        y-=(DH+3*mm)

    y-=GAP
    y=sec_hdr(cv,y,"Investimento")
    y-=GAP

    INV_H=52*mm
    bg(cv,ML,y-INV_H,CW,INV_H,NAVY_DK)
    hl(cv,ML,y,CW,SKY,1.2);hl(cv,ML,y-INV_H,CW,SKY,1.2)
    t(cv,ML+6*mm,y-9*mm,"O QUE ESTÁ INCLUÍDO NESTA PROPOSTA",FB,7.5,SKY)
    INC_L=["Reunião de briefing e recebimento dos projetos","Levantamento quantitativo — Elétrica"]
    INC_R=["Levantamento quantitativo — Hidráulica","Planilha Excel + PDF + Memorial descritivo"]
    for j,item in enumerate(INC_L):
        t(cv,ML+6*mm,y-(16+j*7)*mm,f"+ {item}",F,7.5,G400)
    for j,item in enumerate(INC_R):
        t(cv,ML+CW/2+2*mm,y-(16+j*7)*mm,f"+ {item}",F,7.5,G400)

    hl(cv,ML+4*mm,y-34*mm,CW-8*mm,_tom('valor_v1_fio','primaria',PRETO,0.054),0.8)
    t(cv,ML+6*mm,y-41*mm,"VALOR TOTAL",FB,8,SKY)
    t(cv,ML+6*mm,y-48.5*mm,"Pagamento em 15 DDL após entrega do levantamento completo.",F,7.5,G400)
    rt(cv,ML+CW-4*mm,y-46*mm,val_fmt,FB,22,WHITE)
    y-=(INV_H+GAP)

    y=sec_hdr(cv,y,"Base Normativa Aplicada")
    y-=GAP

    normas=[
        ("NBR 5410:2004","Instalações elétricas de baixa tensão"),
        ("NBR 5626:2020","Sistemas prediais de água fria e água quente"),
        ("NBR 8160:1999","Sistemas prediais de esgoto sanitário e ventilação"),
        ("NBR 10844:1989","Instalações prediais de águas pluviais"),
    ]
    NW2=(CW-4*mm)/2
    for i,(norm,desc_n) in enumerate(normas):
        col=i%2;row=i//2
        xi=ML+col*(NW2+4*mm);yi=y-row*11*mm
        bg(cv,xi,yi-9*mm,NW2,8*mm,WHITE,G200,0.4);bg(cv,xi,yi-9*mm,3,8*mm,SKY)
        t(cv,xi+6*mm,yi-4*mm,norm,FB,7.5,NAVY_DK)
        t(cv,xi+6*mm,yi-7.5*mm,desc_n,F,6.5,G600)

    footer(cv,3,num);cv.showPage()

    # ══ PÁG 4 — CONDIÇÕES + ASSINATURA ══════════════════════
    bg(cv,0,0,W,H,OFF)
    page_hdr(cv,f"{num}  |  {dest_curto}  |  {cliente} / {obra}")
    y=H-38*mm

    y=sec_hdr(cv,y,"Condições Comerciais")
    y-=GAP

    conds=[
        ("Forma de Pagamento",f"Valor integral de {val_fmt} — pagamento em 15 DDL após entrega do levantamento completo"),
        ("Prazo de Entrega",f"{prazo_entrega} — contando a partir do recebimento dos projetos executivos"),
        ("Validade da Proposta",f"Válida até {VALID} — 15 dias corridos a partir da emissão ({EMIS})"),
        ("Início dos Serviços","Em até 3 dias úteis após confirmação formal e recebimento dos projetos executivos"),
        ("Formato de Entrega","Planilha Excel (.xlsx) e PDF — organizados por disciplina e pavimento"),
        ("Não Está Incluído",f"Projetos executivos (fornecidos pela {cliente}) e especificações de equipamentos ativos"),
    ]
    for lbl,txt in conds:
        st_v=ParagraphStyle('cv',fontName=F,fontSize=8,textColor=G600,leading=12)
        p=Paragraph(txt,st_v);_,ph=p.wrap(CW-14*mm,9999)
        BH=ph+10*mm
        bg(cv,ML,y-BH,CW,BH,WHITE,G200,0.4);bg(cv,ML,y-BH,3,BH,SKY)
        t(cv,ML+7*mm,y-6*mm,lbl,FB,8.5,NAVY_DK)
        p.drawOn(cv,ML+7*mm,y-7*mm-ph)
        y-=(BH+3*mm)

    y-=GAP
    y=sec_hdr(cv,y,"Aceite e Assinatura")
    y-=GAP

    nota="Ao assinar abaixo, o contratante confirma o recebimento e a concordância com todos os termos desta proposta técnica comercial."
    st_n=ParagraphStyle('n',fontName=F,fontSize=8,textColor=G600,leading=13)
    p_n=Paragraph(nota,st_n);_,ph_n=p_n.wrap(CW,9999);p_n.drawOn(cv,ML,y-ph_n)
    y-=ph_n+GAP

    # contratada: o responsável técnico da marca (marca.yaml, responsavel)
    sigs=[
        ("CONTRATANTE",dest,cargo),
        ("CONTRATADA",RESP.get("nome") or "",RESP.get("cargo") or ""),
    ]
    GAP_SIG=7*mm;SIG_W=(CW-(len(sigs)-1)*GAP_SIG)/len(sigs);SIG_H=30*mm
    for i,(role,nome,cargo) in enumerate(sigs):
        xi=ML+i*(SIG_W+GAP_SIG)
        bg(cv,xi,y-SIG_H,SIG_W,SIG_H,WHITE,G200,0.5)
        bg(cv,xi,y-8*mm,SIG_W,8*mm,NAVY_DK)
        ct(cv,xi+SIG_W/2,y-5.5*mm,role,FB,6.5,SKY)
        hl(cv,xi+6*mm,y-17*mm,SIG_W-12*mm,G200,0.8)
        ct(cv,xi+SIG_W/2,y-20*mm,"Assinatura",F,7,G400)
        ct(cv,xi+SIG_W/2,y-24.5*mm,nome,FB,7.5,NAVY_DK)
        ct(cv,xi+SIG_W/2,y-28*mm,cargo,F,7,G400)

    y-=SIG_H+8*mm
    ct(cv,W/2,y,f"{CIDADE}, {EMIS}" if CIDADE else EMIS,F,8,G400)

    footer(cv,4,num)
    cv.save()
    print(f"OK: {out_path}")


if __name__ == "__main__":
    # exemplo fictício; troque pelos dados da entrevista. Saída: 1º argumento ou a pasta atual.
    PREF = M.get("prefixo_proposta") or "PRP"
    num = f"{PREF}-{today.strftime('%Y%m')}-001"
    obra = "Residencial Exemplo"
    gerar(
        obra=obra, num=num, valor=8500.00, prazo_entrega="15 de março de 2027",
        dest="Carla Mendes", dest_curto="Carla Mendes", cargo="Coordenadora de Projetos — Construtora Exemplo",
        cliente="Construtora Exemplo",
        out_path=sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.getcwd(), f"{num} - {obra} - R00.pdf"),
    )
