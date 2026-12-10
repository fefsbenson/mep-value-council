# -*- coding: utf-8 -*-
# ====================================================================
#  GERADOR DE PROPOSTA-PACOTE — asset da squad mep-value-council
#  Proposta comercial multi-empreendimento ("escopeta"): N obras num
#  único PDF de 4 páginas, com oferta de pacote fechado vs soma avulsa.
#  Cores, logo e nome da marca configurada (scripts/marca.py), no mesmo
#  padrão da skill mvc-proposta-tecnica. EAP embutida nos valores.
#
#  Validado em produção numa proposta de lote (Lote ConstrutoraC/Construtora V, 4 obras,
#  2026-07-17). Precificação por índice de complexidade, ancorada no
#  Obra S (ver data/projects/construtora-v-4projetos/matriz-precificacao.md).
#
#  USO:
#    1. Preencher o bloco CONFIG abaixo (destinatário, obras, valores,
#       oferta de pacote, número da proposta, logo, output).
#    2. Rodar: python3 gerar-proposta-pacote.py
#       (venv com reportlab+pdfplumber+pillow — ex.: a da skill
#        o .venv da squad).
#    3. Validar com pdfplumber (0 fora-margem, 0 tokens proibidos) + preview.
#
#  REGRAS (lições da squad):
#    - Não inventar dados (cargo, nome, valor). Faltou → perguntar.
#    - Nome de empreendimento = grafia do carimbo/cliente (confirmar).
#    - Anteprojeto: incluir a "Observação de Atenção" (taxa de revisão).
#    - Texto justificado (TA_JUSTIFY) em todos os parágrafos.
#    - Página 4 comporta ~6-8 blocos de condição + assinaturas; se
#      estourar o rodapé, reduzir folga interna/entre blocos.
# ====================================================================
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
import datetime, os

import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca import carregar as _carregar_marca   # marca/marca.yaml (ou MVC_MARCA): /mvc-configurar-marca
_M = _carregar_marca()
EMP = _M.get('nome_curto') or _M['empresa']
EMP_CONTATO = _M['contato'].get('email') or _M['contato'].get('site') or ''
EMP_TAG = (_M.get('descricao') or '').upper()
EMP_PREFIXO = _M.get('prefixo_proposta') or 'PRP'


# ═══════════════════════ CONFIG (preencher) ═══════════════════════
BASE = os.path.dirname(os.path.abspath(__file__))

CONFIG = {
    # Identificação
    "num":        f"{EMP_PREFIXO}-AAAAMM-NNN",           # número sequencial (checar último usado)
    "emissao":    None,                        # None = hoje; ou datetime.date(Y,M,D)
    "validade_dias": 15,
    "logo_path":  _M["logo"]["sobre_escuro"] or "",
    "out_path":   os.path.join(BASE, "..", "data", "proposta-pacote.pdf"),
    "cidade_assinatura": "São Paulo",

    # Destinatário
    "cliente_nome":  "Nome do Contato",
    "cliente_cargo": "Empresa / Cargo",        # cargo neutro se não souber — NÃO inventar
    "cliente_label": "ConstrutoraC — Construtora V",         # rótulo curto no header/rodapé
    "sobre_cliente": "ConstrutoraC / Construtora V",         # como aparece no parágrafo "Sobre"

    # Título da capa
    "titulo":     "Consultoria de Instalações",
    "subtitulo":  "Levantamento  |  Reengenharia  |  EAP",
    "tagline":    "Pacote de N empreendimentos — ConstrutoraC / Construtora V",

    # Empreendimentos: (nome, descrição curta, valor_cheio_com_EAP)
    "empreendimentos": [
        ("Obra A", "N torres · fase · cidade/UF", 20000),
        ("Obra B", "N torres · fase · cidade/UF", 20000),
    ],

    # Oferta de pacote (valor fechado dos N juntos). None = sem oferta (só soma).
    "pacote": 75000,

    # Prazo por obra
    "prazo_obra": "20 dias úteis por obra (levantamento, reengenharia e EAP), com as datas por ordem de prioridade a definir com a ConstrutoraC, a partir do recebimento dos projetos.",

    # Incluir a observação de atenção (anteprojeto/taxa de revisão)?
    "obs_atencao": "Um levantamento preciso exige projeto executivo ou LO (Liberado para Obra). As obras em anteprojeto são levantáveis, mas parte dos itens será estimada. Se a ConstrutoraC optar por iniciar pelo anteprojeto e, quando o executivo/LO for liberado, optar por adequar ou refazer o levantamento, essa atualização terá uma taxa de revisão proporcional ao volume de alterações, definida na análise dos projetos executivos. Essa possibilidade deve ser acordada na reunião de fechamento.",

    # Assinaturas: (papel, nome, cargo)
    "assinaturas": [
        ("CONTRATANTE", "Nome do Contato", "ConstrutoraC / Construtora V"),
        ("CONTRATADA",  _M["responsavel"].get("nome") or "Responsável Técnico", f"{_M['responsavel'].get('cargo') or 'Responsável técnico'} — {EMP}"),
    ],                                     # assinatura única pela contratada (decisão do operador, 01/12/2026, R62.3)
}
# ══════════════════════════════════════════════════════════════════

NAVY = _M['cor']['primaria']
NAVY_DK = _M['cor']['primaria_escura']
SKY = _M['cor']['acento']
SKY_LT = _M['cor']['acento_claro']
OFF = _M['cor']['fundo']
G100    = colors.HexColor('#EDF0F5')
G200    = colors.HexColor('#D6DCE8')
G400    = colors.HexColor('#8A96AB')
G600    = colors.HexColor('#4A5568')
WHITE   = colors.white

W, H   = A4
ML, MR = 22*mm, 22*mm
CW     = W - ML - MR
GAP    = 6*mm
NP     = 4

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

def gerar(cfg):
    LOGO = cfg["logo_path"]
    NUM  = cfg["num"]
    today = cfg["emissao"] or datetime.date.today()
    EMIS  = today.strftime("%d/%m/%Y")
    VALID = (today + datetime.timedelta(days=cfg["validade_dias"])).strftime("%d/%m/%Y")
    HDR_LBL = f'{NUM}  |  {cfg["cliente_label"]}'
    EMPS = cfg["empreendimentos"]
    SOMA = sum(e[2] for e in EMPS)
    PAC  = cfg.get("pacote")

    def logo_img(c,x,y,w=36*mm):
        img=ImageReader(LOGO);iw,ih=img.getSize()
        c.drawImage(LOGO,x,y,width=w,height=w*(ih/iw),mask='auto',preserveAspectRatio=True)
    def page_hdr(c,lbl=""):
        bg(c,0,H-20*mm,W,20*mm,NAVY_DK); logo_img(c,ML,H-16*mm,w=38*mm)
        if lbl: rt(c,W-MR,H-9*mm,lbl,"Helvetica",7.5,G400)
    def footer(c,pg,num):
        FH=13*mm;TY=FH/2-1*mm
        bg(c,0,0,W,FH,NAVY_DK);hl(c,0,FH,W,SKY,0.8)
        t(c,ML,TY,_M["empresa"],"Helvetica",6.5,G400)
        ct(c,W*0.38,TY,EMP_CONTATO,"Helvetica",6.5,SKY_LT)
        ct(c,W*0.62,TY,num,"Helvetica",6.5,SKY_LT)
        rt(c,W-MR,TY,f"Página {pg} / {NP}","Helvetica",6.5,G400)
    def sec_hdr(c,y,title,sub=None):
        bg(c,ML,y-7*mm,3,7*mm,SKY)
        t(c,ML+5*mm,y-5.5*mm,title.upper(),"Helvetica-Bold",12,NAVY_DK)
        if sub: t(c,ML+5*mm,y-9.5*mm,sub,"Helvetica",7.5,G400)
        return y-(11*mm if sub else 9*mm)

    cv = canvas.Canvas(cfg["out_path"], pagesize=A4)
    cv.setTitle(f'Proposta Técnica — {EMP} / {cfg["cliente_label"]}')

    # ══ CAPA ══
    DARK_Y=H*0.42
    bg(cv,0,DARK_Y,W,H-DARK_Y,NAVY_DK); bg(cv,0,0,W,DARK_Y,OFF); hl(cv,0,DARK_Y,W,SKY,1.5)
    for ox,oy,sz,sc in [(W*0.85,H*0.72,50,'#4A6090'),(W*0.85+8,H*0.72-8,72,'#405878')]:
        cv.setStrokeColor(colors.HexColor(sc));cv.setLineWidth(1.2)
        cv.lines([(ox,oy+sz,ox+sz,oy),(ox+sz,oy,ox,oy-sz),(ox,oy-sz,ox-sz,oy),(ox-sz,oy,ox,oy+sz)])
    _img=ImageReader(LOGO);_iw,_ih=_img.getSize()
    LW=52*mm;LH=LW*(_ih/_iw);LY=H-12*mm-LH
    cv.drawImage(LOGO,ML,LY,width=LW,height=LH,mask='auto',preserveAspectRatio=True)
    TAG_Y=LY-7*mm
    t(cv,ML,TAG_Y,EMP_TAG,"Helvetica",7,SKY_LT)
    hl(cv,ML,TAG_Y-5*mm,CW,SKY,1)
    t(cv,ML,TAG_Y-13*mm,"PROPOSTA TÉCNICA COMERCIAL","Helvetica-Bold",8,SKY)
    T1Y=TAG_Y-27*mm
    t(cv,ML,T1Y,cfg["titulo"],"Helvetica-Bold",26,WHITE)
    t(cv,ML,T1Y-12*mm,cfg["subtitulo"],"Helvetica-Bold",16,SKY_LT)
    t(cv,ML,T1Y-21*mm,cfg["tagline"],"Helvetica",9,G400)
    BOX_TOP=T1Y-33*mm;BOX_H=32*mm;BOX_Y=BOX_TOP-BOX_H
    bg(cv,ML,BOX_Y,CW,BOX_H,colors.HexColor('#334668'))
    hl(cv,ML,BOX_TOP,CW,SKY,0.8);hl(cv,ML,BOX_Y,CW,SKY,0.8)
    bg(cv,ML,BOX_TOP-8*mm,CW,8*mm,NAVY_DK)
    t(cv,ML+5*mm,BOX_TOP-6*mm,"DESTINADO A","Helvetica-Bold",6.5,SKY)
    t(cv,ML+5*mm,BOX_TOP-16*mm,cfg["cliente_nome"],"Helvetica-Bold",14,WHITE)
    t(cv,ML+5*mm,BOX_TOP-21.5*mm,cfg["cliente_cargo"],"Helvetica",8.5,SKY_LT)
    hl(cv,ML+5*mm,BOX_TOP-25*mm,CW-10*mm,colors.HexColor('#4A6080'),0.5)
    t(cv,ML+5*mm,BOX_TOP-29.5*mm," · ".join(e[0] for e in EMPS),"Helvetica",8,G400)
    META_MID=BOX_Y-8*mm
    for i,(lbl,val) in enumerate([("PROPOSTA",NUM),("EMISSÃO",EMIS),("VÁLIDA ATÉ",VALID),("ELABORADO POR","Responsável Técnico (exemplo)")]):
        xi=ML+i*(CW/4)+3*mm
        t(cv,xi,META_MID+3*mm,lbl,"Helvetica-Bold",6,SKY)
        t(cv,xi,META_MID-4*mm,val,"Helvetica-Bold",7.5,WHITE)
    SY=DARK_Y-14*mm
    t(cv,ML,SY,"Sobre esta Proposta","Helvetica-Bold",11,NAVY_DK); hl(cv,ML,SY-3*mm,28*mm,SKY,2)
    sobre=(f'A <b>{_M["empresa"]}</b> apresenta à <b>{cfg["sobre_cliente"]}</b> esta proposta de '
           f'<b>{cfg["titulo"]}</b> para {len(EMPS)} empreendimentos. O trabalho é iniciado ainda na fase de '
           f'orçamentação, com três entregáveis por obra: <b>levantamento de quantitativos</b>, <b>análise '
           f'crítica de projeto (engenharia de valor / reengenharia)</b> e <b>Estrutura Analítica de Projeto '
           f'(EAP)</b> pronta para orçamento. O valor de cada obra reflete a complexidade real do levantamento, '
           f'e não apenas o número de unidades.')
    st_s=ParagraphStyle('s',fontName='Helvetica',fontSize=9,textColor=G600,leading=14,alignment=TA_JUSTIFY)
    p_s=Paragraph(sobre,st_s);_,ph_s=p_s.wrap(CW,9999);p_s.drawOn(cv,ML,SY-8*mm-ph_s)
    footer(cv,1,NUM);cv.showPage()

    # ══ PÁG 2 — EMPREENDIMENTOS + ESCOPO ══
    bg(cv,0,0,W,H,OFF); page_hdr(cv,HDR_LBL); y=H-38*mm
    y=sec_hdr(cv,y,"Empreendimentos deste Pacote",f"{len(EMPS)} obras"); y-=GAP
    for nome,desc,_ in EMPS:
        DH=12*mm
        bg(cv,ML,y-DH,CW,DH,WHITE,G200,0.4);bg(cv,ML,y-DH,3,DH,SKY)
        t(cv,ML+7*mm,y-5.5*mm,nome,"Helvetica-Bold",10,NAVY_DK)
        t(cv,ML+7*mm,y-9.5*mm,desc,"Helvetica",7.5,G600)
        y-=(DH+2.5*mm)
    y-=GAP
    y=sec_hdr(cv,y,"Escopo do Serviço","Três entregáveis por empreendimento"); y-=GAP
    st_d=ParagraphStyle('d',fontName='Helvetica',fontSize=8,textColor=G600,leading=12.5,alignment=TA_JUSTIFY)
    itens=[
        ("01","Levantamento de Quantitativos","Levantamento completo de materiais das disciplinas de cada obra — elétrica, telecomunicações, água fria, água quente, hidrossanitário e PPCI — organizado por pavimento e por trecho. O formato de envio do levantamento (por projeto, por unidade ou outra divisão) é definido em conjunto com a ConstrutoraC na reunião de fechamento."),
        ("02","Análise Crítica e Reengenharia de Projeto","Avaliação técnica dos projetos com identificação de melhorias, otimizações e reengenharias que reduzam custo ou aprimorem a execução, com embasamento normativo — apresentadas junto ao levantamento."),
        ("03","Estrutura Analítica de Projeto (EAP)","Elaboração da EAP de cada obra — precificação, organização e entrega da estrutura pronta para orçamento, servindo de base direta para a composição de custos da ConstrutoraC."),
    ]
    for ni,ti,desc in itens:
        p=Paragraph(desc,st_d);_,ph=p.wrap(CW-13*mm,9999);row_h=ph+11*mm
        cv.setFillColor(NAVY);cv.circle(ML+4*mm,y-3.5*mm,4*mm,fill=1,stroke=0)
        cv.setFillColor(WHITE);cv.setFont("Helvetica-Bold",7);cv.drawCentredString(ML+4*mm,y-5*mm,ni)
        t(cv,ML+11*mm,y-2*mm,ti,"Helvetica-Bold",9.5,NAVY_DK)
        p.drawOn(cv,ML+11*mm,y-5*mm-ph); y-=row_h
    footer(cv,2,NUM);cv.showPage()

    # ══ PÁG 3 — INVESTIMENTO (oferta escopeta) ══
    bg(cv,0,0,W,H,OFF); page_hdr(cv,HDR_LBL); y=H-38*mm
    y=sec_hdr(cv,y,"Investimento por Empreendimento","Levantamento + Reengenharia + EAP inclusos em cada valor"); y-=GAP
    bg(cv,ML,y-8*mm,CW,8*mm,NAVY_DK)
    t(cv,ML+6*mm,y-5.5*mm,"EMPREENDIMENTO","Helvetica-Bold",7.5,SKY)
    rt(cv,ML+CW-6*mm,y-5.5*mm,"VALOR (TUDO INCLUSO)","Helvetica-Bold",7.5,SKY); y-=8*mm
    ROW=10*mm
    for idx,(nome,desc,val) in enumerate(EMPS):
        bg(cv,ML,y-ROW,CW,ROW,WHITE if idx%2==0 else G100,G200,0.3)
        t(cv,ML+6*mm,y-6.3*mm,nome,"Helvetica-Bold",9,NAVY_DK)
        rt(cv,ML+CW-6*mm,y-6.3*mm,fmt(val),"Helvetica-Bold",10,NAVY); y-=ROW
    bg(cv,ML,y-9*mm,CW,9*mm,G200)
    t(cv,ML+6*mm,y-6*mm,"SOMA — CONTRATAÇÃO AVULSA (uma obra por vez)","Helvetica-Bold",8,G600)
    rt(cv,ML+CW-6*mm,y-6*mm,fmt(SOMA),"Helvetica-Bold",11,G600); y-=9*mm; y-=GAP
    if PAC:
        econ=SOMA-PAC; INV_H=46*mm
        bg(cv,ML,y-INV_H,CW,INV_H,NAVY_DK); hl(cv,ML,y,CW,SKY,1.2); hl(cv,ML,y-INV_H,CW,SKY,1.2)
        t(cv,ML+6*mm,y-9*mm,f"OFERTA DE PACOTE — OS {len(EMPS)} EMPREENDIMENTOS JUNTOS","Helvetica-Bold",8.5,SKY)
        t(cv,ML+6*mm,y-18*mm,"Valor avulso (soma das obras)","Helvetica",8,G400)
        t(cv,ML+6*mm,y-24.5*mm,fmt(SOMA),"Helvetica",12,G400)
        cv.setStrokeColor(SKY_LT);cv.setLineWidth(1)
        sw=cv.stringWidth(fmt(SOMA),"Helvetica",12); cv.line(ML+6*mm,y-24*mm+1.2*mm,ML+6*mm+sw,y-24*mm+1.2*mm)
        pct=round(econ/SOMA*100)
        t(cv,ML+6*mm,y-33*mm,f"Economia de {fmt(econ)} (≈{pct}%) ao contratar o pacote completo.","Helvetica",7.5,SKY_LT)
        t(cv,ML+CW-6*mm-cv.stringWidth("PACOTE FECHADO","Helvetica-Bold",8),y-16*mm,"PACOTE FECHADO","Helvetica-Bold",8,SKY)
        rt(cv,ML+CW-6*mm,y-30*mm,fmt(PAC),"Helvetica-Bold",30,WHITE); y-=(INV_H+GAP)
    y=sec_hdr(cv,y,"Base Normativa Aplicada"); y-=GAP
    normas=[("NBR 5410:2004","Instalações elétricas de baixa tensão"),("NBR 5626:2020","Sistemas prediais de água fria e água quente"),("NBR 8160:1999","Esgoto sanitário e ventilação"),("NBR 13714 · IT CBMSC","Hidrantes e mangotinhos · PPCI Santa Catarina")]
    NW2=(CW-4*mm)/2
    for i,(norm,dn) in enumerate(normas):
        col=i%2;row=i//2;xi=ML+col*(NW2+4*mm);yi=y-row*11*mm
        bg(cv,xi,yi-9*mm,NW2,8*mm,WHITE,G200,0.4);bg(cv,xi,yi-9*mm,3,8*mm,SKY)
        t(cv,xi+6*mm,yi-4*mm,norm,"Helvetica-Bold",7.5,NAVY_DK)
        t(cv,xi+6*mm,yi-7.5*mm,dn,"Helvetica",6.5,G600)
    footer(cv,3,NUM);cv.showPage()

    # ══ PÁG 4 — CONDIÇÕES + ASSINATURA ══
    bg(cv,0,0,W,H,OFF); page_hdr(cv,HDR_LBL); y=H-38*mm
    y=sec_hdr(cv,y,"Condições Comerciais"); y-=GAP
    conds=[]
    if PAC:
        conds.append(("Oferta de Pacote",f"O valor de {fmt(PAC)} é válido para a contratação dos {len(EMPS)} empreendimentos em conjunto. Na contratação avulsa, prevalecem os valores individuais ({fmt(SOMA)} somados)."))
    conds += [
        ("Escopo por Obra","Cada empreendimento inclui os três entregáveis: levantamento de quantitativos, análise crítica com reengenharias e EAP pronta para orçamento. O formato de envio do levantamento (por projeto, por unidade ou outra divisão) é definido em conjunto com a ConstrutoraC na reunião de fechamento."),
        ("Forma de Pagamento","Pagamento por obra, em 15 DDL após a entrega dos três entregáveis do respectivo empreendimento."),
        ("Prazo de Entrega",cfg["prazo_obra"]),
        ("Projetos e Formato de Entrega","Recebimento dos projetos em DWG e PDF. Entrega do levantamento em Excel, acompanhado de documento técnico em PDF, organizados por disciplina, pavimento e trecho. A divisão final da entrega é decidida em reunião com a ConstrutoraC após o fechamento."),
    ]
    if cfg.get("obs_atencao"):
        conds.append(("Observação de Atenção — Fase do Projeto",cfg["obs_atencao"]))
    conds.append(("Validade da Proposta",f"Válida até {VALID} — {cfg['validade_dias']} dias corridos a partir da emissão ({EMIS})."))
    for lbl,txt in conds:
        st_v=ParagraphStyle('cv',fontName='Helvetica',fontSize=8,textColor=G600,leading=11.5,alignment=TA_JUSTIFY)
        p=Paragraph(txt,st_v);_,ph=p.wrap(CW-14*mm,9999);BH=ph+8*mm
        bg(cv,ML,y-BH,CW,BH,WHITE,G200,0.4);bg(cv,ML,y-BH,3,BH,SKY)
        t(cv,ML+7*mm,y-5.5*mm,lbl,"Helvetica-Bold",8.5,NAVY_DK)
        p.drawOn(cv,ML+7*mm,y-6.5*mm-ph); y-=(BH+2*mm)
    y-=4*mm; y=sec_hdr(cv,y,"Aceite e Assinatura"); y-=4*mm
    nota="Ao assinar abaixo, o contratante confirma o recebimento e a concordância com todos os termos desta proposta técnica comercial."
    st_n=ParagraphStyle('n',fontName='Helvetica',fontSize=8,textColor=G600,leading=13)
    p_n=Paragraph(nota,st_n);_,ph_n=p_n.wrap(CW,9999);p_n.drawOn(cv,ML,y-ph_n); y-=ph_n+5*mm
    _ns=len(cfg["assinaturas"]);GAP_SIG=7*mm;SIG_W=(CW-(_ns-1)*GAP_SIG)/_ns;SIG_H=30*mm
    for i,(role,nome,cargo) in enumerate(cfg["assinaturas"]):
        xi=ML+i*(SIG_W+GAP_SIG)
        bg(cv,xi,y-SIG_H,SIG_W,SIG_H,WHITE,G200,0.5); bg(cv,xi,y-8*mm,SIG_W,8*mm,NAVY_DK)
        ct(cv,xi+SIG_W/2,y-5.5*mm,role,"Helvetica-Bold",6.5,SKY)
        hl(cv,xi+6*mm,y-17*mm,SIG_W-12*mm,G200,0.8)
        ct(cv,xi+SIG_W/2,y-20*mm,"Assinatura","Helvetica",7,G400)
        ct(cv,xi+SIG_W/2,y-24.5*mm,nome,"Helvetica-Bold",7.5,NAVY_DK)
        ct(cv,xi+SIG_W/2,y-28*mm,cargo,"Helvetica",7,G400)
    y-=SIG_H+6*mm
    ct(cv,W/2,y,f'{cfg["cidade_assinatura"]}, {EMIS}',"Helvetica",8,G400)
    footer(cv,4,NUM); cv.save()
    print("OK:",cfg["out_path"])

if __name__ == "__main__":
    gerar(CONFIG)
