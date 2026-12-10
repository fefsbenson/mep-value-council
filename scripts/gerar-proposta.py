# -*- coding: utf-8 -*-
# gerar-proposta.py — GERADOR de proposta de obra única (squad mep-value-council)
# Estende o template proposta_base.py da skill mvc-proposta-tecnica (R13.2). 5 páginas:
# capa | escopo | investimento(+pacote opcional)(+bônus) | observação+normativa | condições+assinatura.
# Cliente, destinatário e cargo são PARÂMETROS (não hardcode). Portável WSL via RTP_WORK (R13.4).
# Convenção de nome (R15.7): "{número} - {Obra} - R{rev}.pdf". Bônus de reengenharias sempre (R15.8).
#  - NOVO bloco: callout de OBSERVAÇÃO (anteprojeto/elétrica) na pág 3
#  - NOVO bloco: box de OFERTA DE PACOTE na pág 3
#  - NOVO bloco: box de BÔNUS (análise de reengenharias sem custo)
#  - 5 páginas: capa | escopo | investimento+pacote+bônus | observação+normativa | condições+assinatura
import os, datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca import carregar as _carregar_marca   # marca/marca.yaml (ou MVC_MARCA): /mvc-configurar-marca
_M = _carregar_marca()
EMP = _M.get('nome_curto') or _M['empresa']
EMP_CONTATO = _M['contato'].get('email') or _M['contato'].get('site') or ''
EMP_TAG = (_M.get('descricao') or '').upper()
EMP_PREFIXO = _M.get('prefixo_proposta') or 'PRP'


NAVY = _M['cor']['primaria']
NAVY_DK = _M['cor']['primaria_escura']
SKY = _M['cor']['acento']
SKY_LT = _M['cor']['acento_claro']
OFF = _M['cor']['fundo']
G200    = colors.HexColor('#D6DCE8')
G400    = colors.HexColor('#8A96AB')
G600    = colors.HexColor('#4A5568')
WHITE   = colors.white
WARN_BG = colors.HexColor('#FBF3E0')   # callout de atenção (fundo âmbar claro)
WARN_BAR= colors.HexColor('#CA8A04')   # barra âmbar (semântica WARN, R13.10)
WARN_TX = colors.HexColor('#7A5B00')

W, H   = A4
ML, MR = 22*mm, 22*mm
CW     = W - ML - MR
GAP    = 6*mm
NP     = 5

WORK   = os.environ.get("RTP_WORK", ".")
LOGO_W = _M["logo"]["sobre_escuro"] or ""
today  = datetime.date.today()
EMIS   = today.strftime("%d/%m/%Y")

# defaults (sobrescritos por parâmetro em gerar())
DEST_NOME  = "A definir"
DEST_CARGO = "A definir"
CLIENTE    = "Cliente"

def fmt(v):
    return f"R$ {v:,.2f}".replace(",","X").replace(".",",").replace("X",".")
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
    img=ImageReader(LOGO_W);iw,ih=img.getSize()
    c.drawImage(LOGO_W,x,y,width=w,height=w*(ih/iw),mask='auto',preserveAspectRatio=True)
def page_hdr(c,lbl=""):
    bg(c,0,H-20*mm,W,20*mm,NAVY_DK)
    logo_img(c,ML,H-16*mm,w=38*mm)
    if lbl: rt(c,W-MR,H-9*mm,lbl,"Helvetica",7.5,G400)
def footer(c,pg,num,np=NP):
    FH=13*mm;TY=FH/2-1*mm
    bg(c,0,0,W,FH,NAVY_DK);hl(c,0,FH,W,SKY,0.8)
    t(c,ML,TY,_M["empresa"],"Helvetica",6.5,G400)
    ct(c,W*0.38,TY,EMP_CONTATO,"Helvetica",6.5,SKY_LT)
    ct(c,W*0.62,TY,num,"Helvetica",6.5,SKY_LT)
    rt(c,W-MR,TY,f"Página {pg} / {np}","Helvetica",6.5,G400)
def sec_hdr(c,y,title,sub=None):
    bg(c,ML,y-7*mm,3,7*mm,SKY)
    t(c,ML+5*mm,y-5.5*mm,title.upper(),"Helvetica-Bold",12,NAVY_DK)
    if sub: t(c,ML+5*mm,y-9.5*mm,sub,"Helvetica",7.5,G400)
    return y-(11*mm if sub else 9*mm)

def callout(c,y,titulo,texto):
    """Bloco de OBSERVAÇÃO com barra âmbar (WARN). Retorna novo y."""
    st=ParagraphStyle('wr',fontName='Helvetica',fontSize=8,textColor=WARN_TX,leading=12.5)
    p=Paragraph(texto,st);_,ph=p.wrap(CW-14*mm,9999)
    BH=ph+13*mm
    bg(c,ML,y-BH,CW,BH,WARN_BG,WARN_BAR,0.4);bg(c,ML,y-BH,3,BH,WARN_BAR)
    t(c,ML+7*mm,y-6.5*mm,titulo.upper(),"Helvetica-Bold",8.5,WARN_TX)
    p.drawOn(c,ML+7*mm,y-8.5*mm-ph)
    return y-(BH+GAP)

def bonus_box(c,y):
    """Box verde de BÔNUS: análise de reengenharias sem custo. Retorna novo y."""
    BONUS_BG=colors.HexColor('#EAF6EE');BONUS_BAR=colors.HexColor('#2E8B57');BONUS_TX=colors.HexColor('#1E5E3A')
    st=ParagraphStyle('bn',fontName='Helvetica',fontSize=8,textColor=G600,leading=12)
    txt=("Sem custo adicional, ao final do levantamento a " + EMP + " entrega uma <b>análise de "
         "reengenharias aplicáveis</b> ao projeto, caso existam — oportunidades de otimização de "
         "custo com segurança normativa preservada, identificadas durante o levantamento (revisão "
         "de dimensionamento, trajetos, materiais e coordenação entre disciplinas). É um "
         "<b>bônus de valor</b> incluído nesta proposta; quando não houver oportunidade relevante, "
         "isso também é informado com transparência.")
    p=Paragraph(txt,st);_,ph=p.wrap(CW-14*mm,9999)
    BH=ph+13*mm
    bg(c,ML,y-BH,CW,BH,BONUS_BG,BONUS_BAR,0.5);bg(c,ML,y-BH,3,BH,BONUS_BAR)
    t(c,ML+7*mm,y-7*mm,"BÔNUS INCLUÍDO — ANÁLISE DE REENGENHARIAS","Helvetica-Bold",9,BONUS_TX)
    p.drawOn(c,ML+7*mm,y-9.5*mm-ph)
    return y-(BH+GAP)

def pacote_box(c,y,val_avulso,val_pacote,total_pacote,economia,obra_outra):
    """Box SKY de oferta de pacote. Retorna novo y."""
    BH=30*mm
    bg(c,ML,y-BH,CW,BH,colors.HexColor('#EAF4FB'),SKY,0.6);bg(c,ML,y-BH,3,BH,SKY)
    t(c,ML+7*mm,y-7*mm,"OFERTA DE PACOTE — DUAS OBRAS","Helvetica-Bold",9,NAVY_DK)
    st=ParagraphStyle('pk',fontName='Helvetica',fontSize=8,textColor=G600,leading=12)
    txt=(f"Ao fechar este levantamento em conjunto com o <b>{obra_outra}</b>, aplica-se "
         f"<b>10% de desconto por obra</b>: cada levantamento passa de {fmt(val_avulso)} para "
         f"<b>{fmt(val_pacote)}</b>, totalizando <b>{fmt(total_pacote)}</b> pelas duas obras "
         f"(economia de {fmt(economia)}).")
    p=Paragraph(txt,st);_,ph=p.wrap(CW-14*mm,9999);p.drawOn(c,ML+7*mm,y-11*mm-ph)
    return y-(BH+GAP)

def gerar(obra, num, valor_avulso, prazo_entrega, obs_titulo, obs_texto, out_path,
          cliente=CLIENTE, dest_nome=DEST_NOME, dest_cargo=DEST_CARGO,
          com_pacote=False, valor_pacote=0, total_pacote=0, economia=0, obra_outra=""):
    VALID=(today+datetime.timedelta(days=15)).strftime("%d/%m/%Y")
    val_fmt=fmt(valor_avulso)
    cv=canvas.Canvas(out_path,pagesize=A4)
    cv.setTitle(f"Proposta Técnica — {EMP} / {cliente} / {obra}")

    # ══ CAPA ══
    DARK_Y=H*0.42
    bg(cv,0,DARK_Y,W,H-DARK_Y,NAVY_DK);bg(cv,0,0,W,DARK_Y,OFF);hl(cv,0,DARK_Y,W,SKY,1.5)
    for ox,oy,sz,sc in [(W*0.85,H*0.72,50,'#4A6090'),(W*0.85+8,H*0.72-8,72,'#405878')]:
        cv.setStrokeColor(colors.HexColor(sc));cv.setLineWidth(1.2)
        cv.lines([(ox,oy+sz,ox+sz,oy),(ox+sz,oy,ox,oy-sz),(ox,oy-sz,ox-sz,oy),(ox-sz,oy,ox,oy+sz)])
    _img=ImageReader(LOGO_W);_iw,_ih=_img.getSize()
    LW=52*mm;LH=LW*(_ih/_iw);LY=H-12*mm-LH
    cv.drawImage(LOGO_W,ML,LY,width=LW,height=LH,mask='auto',preserveAspectRatio=True)
    TAG_Y=LY-7*mm
    t(cv,ML,TAG_Y,EMP_TAG,"Helvetica",7,SKY_LT)
    hl(cv,ML,TAG_Y-5*mm,CW,SKY,1)
    t(cv,ML,TAG_Y-13*mm,"PROPOSTA TÉCNICA COMERCIAL","Helvetica-Bold",8,SKY)
    T1Y=TAG_Y-27*mm
    t(cv,ML,T1Y,"Levantamento de Materiais","Helvetica-Bold",26,WHITE)
    t(cv,ML,T1Y-12*mm,"Elétrica  |  Hidráulica","Helvetica-Bold",17,SKY_LT)
    t(cv,ML,T1Y-21*mm,f"Levantamento quantitativo completo — {obra}","Helvetica",9,G400)
    BOX_TOP=T1Y-33*mm;BOX_H=32*mm;BOX_Y=BOX_TOP-BOX_H
    bg(cv,ML,BOX_Y,CW,BOX_H,colors.HexColor('#334668'))
    hl(cv,ML,BOX_TOP,CW,SKY,0.8);hl(cv,ML,BOX_Y,CW,SKY,0.8)
    bg(cv,ML,BOX_TOP-8*mm,CW,8*mm,NAVY_DK)
    t(cv,ML+5*mm,BOX_TOP-6*mm,"DESTINADO A","Helvetica-Bold",6.5,SKY)
    t(cv,ML+5*mm,BOX_TOP-16*mm,dest_nome,"Helvetica-Bold",14,WHITE)
    t(cv,ML+5*mm,BOX_TOP-21.5*mm,dest_cargo,"Helvetica",8.5,SKY_LT)
    hl(cv,ML+5*mm,BOX_TOP-25*mm,CW-10*mm,colors.HexColor('#4A6080'),0.5)
    t(cv,ML+5*mm,BOX_TOP-29.5*mm,obra,"Helvetica",8,G400)
    META_MID=BOX_Y-8*mm
    for i,(lbl,val) in enumerate([("PROPOSTA",num),("EMISSÃO",EMIS),
                                    ("VÁLIDA ATÉ",VALID),("ELABORADO POR","Responsável Técnico (exemplo)")]):
        xi=ML+i*(CW/4)+3*mm
        t(cv,xi,META_MID+3*mm,lbl,"Helvetica-Bold",6,SKY)
        t(cv,xi,META_MID-4*mm,val,"Helvetica-Bold",7.5,WHITE)
    SY=DARK_Y-14*mm
    t(cv,ML,SY,"Sobre esta Proposta","Helvetica-Bold",11,NAVY_DK)
    hl(cv,ML,SY-3*mm,28*mm,SKY,2)
    sobre=(f"A <b>{_M['empresa']}</b> apresenta esta proposta técnica à <b>" + cliente + "</b> para a "
           f"realização do <b>Levantamento Quantitativo de Materiais</b> das disciplinas de <b>Elétrica</b> "
           f"e <b>Hidráulica</b> do empreendimento <b>{obra}</b>. O levantamento será elaborado com base "
           f"nos projetos executivos fornecidos pelo cliente, com entrega prevista em <b>{prazo_entrega}</b>.")
    st_s=ParagraphStyle('s',fontName='Helvetica',fontSize=9,textColor=G600,leading=14)
    p_s=Paragraph(sobre,st_s);_,ph_s=p_s.wrap(CW,9999);p_s.drawOn(cv,ML,SY-8*mm-ph_s)
    footer(cv,1,num);cv.showPage()

    # ══ PÁG 2 — ESCOPO ══
    bg(cv,0,0,W,H,OFF);page_hdr(cv,f"{num}  |  {dest_nome}  |  {cliente} / {obra}")
    y=H-38*mm;y=sec_hdr(cv,y,"Escopo do Serviço","O que será realizado nesta consultoria");y-=GAP
    itens=[
        ("01","Recebimento e Análise dos Projetos Executivos",
         "Reunião de briefing com a equipe da ConstrutoraI, recebimento dos projetos executivos em formato "
         "digital (PDF/DWG) das disciplinas de Elétrica e Hidráulica, e alinhamento de premissas "
         "e critérios de levantamento."),
        ("02","Levantamento Quantitativo — Elétrica",
         "Levantamento completo de materiais da disciplina elétrica: eletrodutos corrugados e rígidos, "
         "eletrocalhas, caixas de passagem e de embutir, tomadas, interruptores, quadros de "
         "distribuição, luminárias, cabos e demais acessórios — organizados por pavimento."),
        ("03","Levantamento Quantitativo — Hidráulica",
         "Levantamento de tubulações e conexões de água fria, incêndio, recalque, esgoto, águas "
         "pluviais e ventilação: tubos, conexões, registros, ralos, caixas sifonadas e demais "
         "componentes, organizados por pavimento e sistema. Inclui rede de gás (GLP)."),
        ("04","Consolidação e Entrega",
         f"Organização dos quantitativos em planilha estruturada por disciplina e pavimento, com "
         f"lista de materiais consolidada e memorial descritivo das premissas adotadas. Entrega em "
         f"formato PDF e Excel em <b>{prazo_entrega}</b>."),
    ]
    st_d=ParagraphStyle('d',fontName='Helvetica',fontSize=8,textColor=G600,leading=12.5)
    for num_i,title,desc in itens:
        p=Paragraph(desc,st_d);_,ph=p.wrap(CW-13*mm,9999);row_h=ph+13*mm
        cv.setFillColor(NAVY);cv.circle(ML+4*mm,y-3.5*mm,4*mm,fill=1,stroke=0)
        cv.setFillColor(WHITE);cv.setFont("Helvetica-Bold",7);cv.drawCentredString(ML+4*mm,y-5*mm,num_i)
        t(cv,ML+11*mm,y-2*mm,title,"Helvetica-Bold",9.5,NAVY_DK)
        p.drawOn(cv,ML+11*mm,y-5*mm-ph);y-=row_h
    footer(cv,2,num);cv.showPage()

    # ══ PÁG 3 — INVESTIMENTO + OBSERVAÇÃO + PACOTE ══
    bg(cv,0,0,W,H,OFF);page_hdr(cv,f"{num}  |  {dest_nome}  |  {cliente} / {obra}")
    y=H-38*mm;y=sec_hdr(cv,y,"Investimento");y-=GAP
    INV_H=44*mm
    bg(cv,ML,y-INV_H,CW,INV_H,NAVY_DK);hl(cv,ML,y,CW,SKY,1.2);hl(cv,ML,y-INV_H,CW,SKY,1.2)
    t(cv,ML+6*mm,y-9*mm,"O QUE ESTÁ INCLUÍDO NESTA PROPOSTA","Helvetica-Bold",7.5,SKY)
    INC_L=["Reunião de briefing e recebimento dos projetos","Levantamento quantitativo — Elétrica"]
    INC_R=["Levantamento quantitativo — Hidráulica + Gás","Planilha Excel + PDF + Memorial descritivo"]
    for j,item in enumerate(INC_L): t(cv,ML+6*mm,y-(16+j*7)*mm,f"+ {item}","Helvetica",7.5,G400)
    for j,item in enumerate(INC_R): t(cv,ML+CW/2+2*mm,y-(16+j*7)*mm,f"+ {item}","Helvetica",7.5,G400)
    hl(cv,ML+4*mm,y-30*mm,CW-8*mm,colors.HexColor('#3A5070'),0.8)
    t(cv,ML+6*mm,y-37*mm,"VALOR (OBRA AVULSA)" if com_pacote else "VALOR TOTAL","Helvetica-Bold",8,SKY)
    t(cv,ML+6*mm,y-42*mm,"Pagamento em 15 DDL após entrega do levantamento completo.","Helvetica",7,G400)
    rt(cv,ML+CW-4*mm,y-40*mm,val_fmt,"Helvetica-Bold",22,WHITE)
    y-=(INV_H+GAP)
    # pacote (opcional)
    if com_pacote:
        y=pacote_box(cv,y,valor_avulso,valor_pacote,total_pacote,economia,obra_outra)
    # bônus: análise de reengenharias sem custo
    y=bonus_box(cv,y)
    footer(cv,3,num);cv.showPage()

    # ══ PÁG 4 — OBSERVAÇÃO + BASE NORMATIVA ══
    bg(cv,0,0,W,H,OFF);page_hdr(cv,f"{num}  |  {dest_nome}  |  {cliente} / {obra}")
    y=H-38*mm
    # observação
    y=sec_hdr(cv,y,"Observações");y-=GAP
    y=callout(cv,y,obs_titulo,obs_texto)
    y-=GAP*0.5
    # base normativa compacta
    y=sec_hdr(cv,y,"Base Normativa Aplicada");y-=GAP
    normas=[("NBR 5410","Instalações elétricas de baixa tensão"),
            ("NBR 5626","Sistemas prediais de água fria e quente"),
            ("NBR 8160","Esgoto sanitário e ventilação"),
            ("NBR 10844","Instalações prediais de águas pluviais")]
    NW2=(CW-4*mm)/2
    for i,(norm,desc_n) in enumerate(normas):
        col=i%2;row=i//2;xi=ML+col*(NW2+4*mm);yi=y-row*11*mm
        bg(cv,xi,yi-9*mm,NW2,8*mm,WHITE,G200,0.4);bg(cv,xi,yi-9*mm,3,8*mm,SKY)
        t(cv,xi+6*mm,yi-4*mm,norm,"Helvetica-Bold",7.5,NAVY_DK)
        t(cv,xi+6*mm,yi-7.5*mm,desc_n,"Helvetica",6.5,G600)
    footer(cv,4,num);cv.showPage()

    # ══ PÁG 5 — CONDIÇÕES + ASSINATURA ══
    bg(cv,0,0,W,H,OFF);page_hdr(cv,f"{num}  |  {dest_nome}  |  {cliente} / {obra}")
    y=H-38*mm;y=sec_hdr(cv,y,"Condições Comerciais");y-=GAP
    conds=[
        ("Forma de Pagamento",f"Valor de {val_fmt}{' (obra avulsa)' if com_pacote else ''} — pagamento em 15 DDL após entrega do levantamento completo"),
        ("Prazo de Entrega",f"{prazo_entrega} — contando a partir do recebimento dos projetos executivos"),
        ("Validade da Proposta",f"Válida até {VALID} — 15 dias corridos a partir da emissão ({EMIS})"),
        ("Início dos Serviços","Em até 3 dias úteis após confirmação formal e recebimento dos projetos executivos"),
        ("Formato de Entrega","Planilha Excel (.xlsx) e PDF — organizados por disciplina e pavimento"),
        ("Bônus Incluído (sem custo)","Análise de reengenharias aplicáveis ao projeto, caso existam — oportunidades de otimização de custo com segurança normativa preservada, entregues junto ao levantamento"),
        ("Não Está Incluído","Projetos executivos (fornecidos pelo cliente) e especificações de equipamentos ativos"),
    ]
    for lbl,txt in conds:
        st_v=ParagraphStyle('cv',fontName='Helvetica',fontSize=8,textColor=G600,leading=12)
        p=Paragraph(txt,st_v);_,ph=p.wrap(CW-14*mm,9999);BH=ph+10*mm
        bg(cv,ML,y-BH,CW,BH,WHITE,G200,0.4);bg(cv,ML,y-BH,3,BH,SKY)
        t(cv,ML+7*mm,y-6*mm,lbl,"Helvetica-Bold",8.5,NAVY_DK)
        p.drawOn(cv,ML+7*mm,y-7*mm-ph);y-=(BH+3*mm)
    y-=GAP;y=sec_hdr(cv,y,"Aceite e Assinatura");y-=GAP
    nota="Ao assinar abaixo, o contratante confirma o recebimento e a concordância com todos os termos desta proposta técnica comercial."
    st_n=ParagraphStyle('n',fontName='Helvetica',fontSize=8,textColor=G600,leading=13)
    p_n=Paragraph(nota,st_n);_,ph_n=p_n.wrap(CW,9999);p_n.drawOn(cv,ML,y-ph_n);y-=ph_n+GAP
    # assinatura única pela contratada (decisão do operador, 01/12/2026, R62.3)
    sigs=[("CONTRATANTE",dest_nome,"Gerente de Projetos — ConstrutoraI"),
          ("CONTRATADA", _M["responsavel"].get("nome") or "Responsável Técnico", f"{_M['responsavel'].get('cargo') or 'Responsável técnico'} — {EMP}")]
    GAP_SIG=7*mm;SIG_W=(CW-(len(sigs)-1)*GAP_SIG)/len(sigs);SIG_H=30*mm
    for i,(role,nome,cargo) in enumerate(sigs):
        xi=ML+i*(SIG_W+GAP_SIG)
        bg(cv,xi,y-SIG_H,SIG_W,SIG_H,WHITE,G200,0.5);bg(cv,xi,y-8*mm,SIG_W,8*mm,NAVY_DK)
        ct(cv,xi+SIG_W/2,y-5.5*mm,role,"Helvetica-Bold",6.5,SKY)
        hl(cv,xi+6*mm,y-17*mm,SIG_W-12*mm,G200,0.8)
        ct(cv,xi+SIG_W/2,y-20*mm,"Assinatura","Helvetica",7,G400)
        ct(cv,xi+SIG_W/2,y-24.5*mm,nome,"Helvetica-Bold",7.5,NAVY_DK)
        ct(cv,xi+SIG_W/2,y-28*mm,cargo,"Helvetica",7,G400)
    y-=SIG_H+8*mm;ct(cv,W/2,y,f"São Paulo, {EMIS}","Helvetica",8,G400)
    footer(cv,5,num);cv.save();print(f"OK: {out_path}")


OBRAA_OBS=("Observação — Fase do projeto",
    "O material disponibilizado encontra-se em fase de <b>anteprojeto</b> (elétrica e hidráulica em "
    "implantação geral, sem plantas de pavimento, quadros de carga, prumadas ou detalhe de apartamento). "
    "O levantamento padrão pressupõe <b>projeto executivo liberado à obra</b>. Caso o cliente opte por "
    "prosseguir sobre o anteprojeto, parte expressiva dos quantitativos será <b>inferida por estimativa</b> "
    "(área, tipologia e índices), e não levantada por prancha — o que reduz a precisão e pode divergir do "
    "executivo final. A decisão de aguardar o executivo ou prosseguir com inferência cabe ao cliente. O "
    "preço e o prazo acima referem-se ao levantamento sobre projeto executivo.")

OBRAP2_OBS=("Observação — Escopo elétrico",
    "A disciplina de <b>hidráulica</b> encontra-se em <b>projeto executivo</b> e permite levantamento por "
    "prancha (detalhes de apartamento em escala 1:25, com pontos cotados). O <b>projeto elétrico</b> ainda "
    "não foi disponibilizado. O preço acima já contempla o levantamento das duas disciplinas (escopo "
    "pleno elétrico + hidráulico); a elétrica será levantada assim que as respectivas pranchas forem "
    "liberadas, <b>sem custo adicional</b>.")

HORIZON_OBS=("Observação — Base do levantamento",
    "O levantamento padrão pressupõe <b>projeto executivo liberado à obra</b>. O preço e o prazo "
    "acima referem-se ao levantamento sobre os projetos executivos de <b>elétrica e hidráulica</b>. "
    "Caso algum projeto seja disponibilizado apenas em anteprojeto, parte dos quantitativos precisará "
    "ser <b>inferida por estimativa</b> em vez de levantada por prancha — o que reduz a precisão; a "
    "decisão de aguardar o executivo ou prosseguir com inferência cabe ao cliente.")

# CONVENÇÃO DE NOME (operador, 2026-07-24): "{número da proposta} - {Obra} - R{revisão}.pdf"
def nome_pdf(num, obra, rev):
    return f"{num} - {obra} - R{rev:02d}.pdf"

# ─────────────────────────────────────────────────────────────────────────────
# GERADOR OFICIAL single-obra. Como usar:
#   1. Editar o bloco CONFIG abaixo com os dados da proposta.
#   2. Rodar:  RTP_WORK=/caminho/trabalho python3 gerar-proposta.py
#   3. PDF sai em {RTP_WORK}/out/ no padrão de nome (R15.7).
#   4. VALIDAR com pdfplumber antes de entregar (R13.6): 0 fora-margem, 0 (cid:).
# Multi-obra com pacote → usar scripts/gerar-proposta-pacote.py.
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    OUT=os.path.join(WORK,"out"); os.makedirs(OUT,exist_ok=True)

    # ═══════════════ CONFIG (editar por proposta) ═══════════════
    CLIENTE     = "Cliente Exemplo"
    DEST_NOME_  = "Nome do Contato"
    DEST_CARGO_ = "Cargo — Cliente"
    OBRA        = "Empreendimento Exemplo"
    NUM         = f"{EMP_PREFIXO}-AAAAMM-NNN"
    REV         = 0
    VALOR       = 10000.00
    PRAZO       = "15 dias úteis"
    OBS_TITULO  = "Observação — Base do levantamento"
    OBS_TEXTO   = ("O levantamento padrão pressupõe <b>projeto executivo liberado à obra</b>. "
                   "O preço e o prazo referem-se ao levantamento sobre os projetos executivos.")
    # ════════════════════════════════════════════════════════════

    gerar(obra=OBRA, num=NUM, valor_avulso=VALOR, prazo_entrega=PRAZO,
          cliente=CLIENTE, dest_nome=DEST_NOME_, dest_cargo=DEST_CARGO_,
          obs_titulo=OBS_TITULO, obs_texto=OBS_TEXTO, com_pacote=False,
          out_path=os.path.join(OUT, nome_pdf(NUM, OBRA, REV)))
    print("Proposta gerada em", OUT, "— validar com pdfplumber antes de entregar.")
