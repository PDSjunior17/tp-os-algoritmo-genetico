// Gera apresentacao.pptx (9 slides, 16:9).  Uso: node gerar_slides.js <skill_dir> <saida.pptx>
// Requer pptxgenjs.  Os graficos vem de ../resultados/ (gerados por experimentos.py).
const path = require("path");
const pptxgen = require("pptxgenjs");
const SKILL = process.argv[2];
const OUT = process.argv[3] || "apresentacao.pptx";
const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));
const RES = path.join(__dirname, "..", "resultados");

const THEME = {
  name: "AG Rastrigin",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "10222F", lt1: "FFFFFF", dk2: "0B3C49", lt2: "EAF2F1",
    accent1: "0E7C7B", accent2: "F4A259", accent3: "2E9E5B",
    accent4: "C8553D", accent5: "5B7C99", accent6: "8AA29E",
    hlink: "0E7C7B", folHlink: "5B7C99",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Trabalho 2 - Algoritmo Genetico (Rastrigin com restricoes)";
pres.author = "Paulo Dimas e Charles Meira";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "ESCURO",
  background: { color: HEX.dk2 },
  objects: [],
  slideNumber: { x: 9.2, y: 5.25, w: 0.5, h: 0.25, color: C.accent6, fontSize: 10 },
});
pres.defineSlideMaster({
  title: "CLARO",
  background: { color: HEX.lt1 },
  objects: [],
  slideNumber: { x: 9.2, y: 5.25, w: 0.5, h: 0.25, color: C.accent6, fontSize: 10 },
});

const SH = () => ({ type: "outer", color: "000000", opacity: 0.15, blur: 6, offset: 2, angle: 90 });

function titulo(slide, texto, cor) {
  slide.addText(texto, {
    x: 0.5, y: 0.3, w: 9, h: 0.7, fontSize: 30, bold: true, fontFace: "Cambria",
    color: cor || C.text2, margin: 0, isTextBox: true, objectName: "Titulo",
  });
}
function circulo(slide, n, x, y, cor) {
  slide.addShape(pres.ShapeType.ellipse, { x, y, w: 0.42, h: 0.42, fill: { color: cor || C.accent1 }, line: { color: cor || C.accent1 } });
  slide.addText(String(n), { x, y, w: 0.42, h: 0.42, align: "center", valign: "middle", fontSize: 14, bold: true, color: C.background1, margin: 0, isTextBox: true });
}

// ---------- 1. Abertura ----------
{
  const s = pres.addSlide({ masterName: "ESCURO" });
  s.addText("Algoritmo Genético para um Rastrigin com restrições", {
    x: 0.7, y: 1.3, w: 8.6, h: 1.6, fontSize: 40, bold: true, fontFace: "Cambria", color: C.background1,
    margin: 0, valign: "top", isTextBox: true, objectName: "Titulo",
  });
  s.addText("Codificação real, vetorizado em NumPy", {
    x: 0.7, y: 3.0, w: 8.6, h: 0.5, fontSize: 20, color: C.accent6, margin: 0, isTextBox: true,
  });
  s.addText("Trabalho 2  ·  Paulo Dimas e Charles Meira", {
    x: 0.7, y: 4.5, w: 8.6, h: 0.4, fontSize: 16, color: C.background2, margin: 0, isTextBox: true,
  });
  s.addNotes("Abertura (0:00-0:30). Troque [NOME] pelo seu nome. Texto completo no roteiro, passo 1.");
}

// ---------- 2. O problema ----------
{
  const s = pres.addSlide({ masterName: "CLARO" });
  titulo(s, "O problema: ótimo entre pontos isolados");
  s.addText([
    { text: "Minimizar o Rastrigin em n variáveis", options: { bold: true, breakLine: true } },
    { text: "f(x) = 10n + Σ [ xᵢ² − 10 cos(2π xᵢ) ]", options: { breakLine: true } },
    { text: "com xᵢ ∈ [−5,12; 5,12]", options: { breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 8 } },
    { text: "Sujeito a, para cada i", options: { bold: true, breakLine: true } },
    { text: "g: sen(2π xᵢ) + 0,5 ≤ 0", options: { breakLine: true } },
    { text: "h: cos(2π xᵢ) + 0,5 = 0   (|h| ≤ 1e-4)" },
  ], { x: 0.5, y: 1.25, w: 4.7, h: 2.2, fontSize: 15, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "Formulas" });
  s.addShape(pres.ShapeType.roundRect, { x: 0.5, y: 3.65, w: 4.7, h: 1.2, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 } });
  s.addText([
    { text: "Ótimo: xᵢ = −1/3, f = 15,111 · n", options: { bold: true, breakLine: true } },
    { text: "Os demais pontos viáveis são armadilhas: viáveis, porém errados." },
  ], { x: 0.7, y: 3.7, w: 4.3, h: 1.1, fontSize: 14, color: C.text1, margin: 0, valign: "middle", isTextBox: true });

  // reta com os pontos viaveis x = -1/3 + k
  const px = (x) => 5.6 + (x + 1.9) * 0.88;
  s.addText("Pontos viáveis em cada variável", { x: 5.5, y: 1.25, w: 4.1, h: 0.35, fontSize: 14, bold: true, color: C.text2, margin: 0, isTextBox: true });
  s.addShape(pres.ShapeType.line, { x: 5.5, y: 3.0, w: 4.0, h: 0, line: { color: C.accent6, width: 2 } });
  [[-4 / 3, -1], [-1 / 3, 0], [2 / 3, 1], [5 / 3, 2]].forEach(([x, k]) => {
    const otimo = k === 0;
    const d = otimo ? 0.5 : 0.34;
    s.addShape(pres.ShapeType.ellipse, {
      x: px(x) - d / 2, y: 3.0 - d / 2, w: d, h: d,
      fill: { color: otimo ? C.accent3 : C.accent2 }, line: { color: C.background1, width: 1.5 },
      shadow: SH(), objectName: otimo ? "Otimo" : "Armadilha",
    });
    s.addText(`k = ${k}`, { x: px(x) - 0.45, y: 3.38, w: 0.9, h: 0.3, align: "center", fontSize: 12, color: C.text1, margin: 0, isTextBox: true });
    s.addText(otimo ? "ótimo" : "armadilha", { x: px(x) - 0.55, y: otimo ? 2.1 : 2.3, w: 1.1, h: 0.3, align: "center", fontSize: 12, bold: otimo, color: otimo ? C.accent3 : C.accent4, margin: 0, isTextBox: true });
  });
  s.addText("x = −1/3 + k", { x: 5.5, y: 4.05, w: 4.0, h: 0.35, align: "center", fontSize: 14, italic: true, color: C.text2, margin: 0, isTextBox: true });
  s.addNotes("Passo 2 do roteiro (0:30-1:15). Aponte os pontos amarelos (armadilhas) e o verde (otimo).");
}

// ---------- 3. Operadores ----------
{
  const s = pres.addSlide({ masterName: "CLARO" });
  titulo(s, "Como o algoritmo funciona");
  const cards = [
    ["Seleção", "Torneio binário estocástico: i vence j com probabilidade proporcional ao ranking linear"],
    ["Cruzamento", "BLX-α: cada gene sorteado num intervalo ao redor dos pais"],
    ["Mutação", "Não uniforme de Michalewicz: passos grandes no início, finos no fim"],
    ["Elitismo e limites", "2 melhores passam direto; indivíduos fora de [−5,12; 5,12] são refletidos"],
    ["Vetorização", "População é uma matriz (npop, nvar); o único laço é o das gerações"],
    ["População", "60, 250 e 400 indivíduos para nvar = 2, 5 e 10"],
  ];
  cards.forEach(([t, d], i) => {
    const col = i % 3, lin = Math.floor(i / 3);
    const x = 0.5 + col * 3.07, y = 1.3 + lin * 1.95;
    s.addShape(pres.ShapeType.roundRect, { x, y, w: 2.85, h: 1.75, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, shadow: SH() });
    circulo(s, i + 1, x + 0.2, y + 0.18);
    s.addText(t, { x: x + 0.75, y: y + 0.18, w: 1.95, h: 0.42, fontSize: 16, bold: true, color: C.text2, margin: 0, valign: "middle", isTextBox: true });
    s.addText(d, { x: x + 0.2, y: y + 0.72, w: 2.45, h: 0.95, fontSize: 13, color: C.text1, margin: 0, valign: "top", isTextBox: true });
  });
  s.addNotes("Passo 3 do roteiro (1:15-2:15). Nao precisa mostrar codigo aqui.");
}

// ---------- 4. Restricoes ----------
{
  const s = pres.addSlide({ masterName: "CLARO" });
  titulo(s, "Restrições: Deb com ε decrescente");
  s.addText([
    { text: "v = Σ ( max(0, gᵢ) + |hᵢ| )", options: { bold: true, breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 6 } },
    { text: "v ≤ ε: viável, compara-se por f", options: { bullet: true, breakLine: true } },
    { text: "v > ε: compara-se pela violação v", options: { bullet: true, breakLine: true } },
    { text: "Viável sempre vence inviável", options: { bullet: true, breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 6 } },
    { text: "Início: f leva a população perto de 0. Com ε menor, ela escorrega para −1/3 e não para 2/3.", options: {} },
  ], { x: 0.5, y: 1.25, w: 4.0, h: 3.5, fontSize: 15, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true });
  s.addChart(pres.charts.LINE, [{
    name: "ε por variável", labels: ["0%", "20%", "40%", "60%", "70%", "80%", "85%", "100%"],
    values: [2.5, 2.5, 2.5, 2.5, 1.5, 0.5, 0, 0],
  }], {
    x: 4.8, y: 1.15, w: 4.7, h: 3.6, showTitle: true, title: "Cronograma de ε (por variável)", titleFontSize: 14, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
    chartColors: [HEX.accent1], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 7,
    catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.dk1, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 12, valAxisLabelFontSize: 12,
    valAxisMinVal: 0, valAxisMaxVal: 3, valAxisMajorUnit: 1,
    valGridLine: { color: "D5E2E0", size: 0.75 }, catGridLine: { style: "none" }, showLegend: false,
    showCatAxisTitle: true, catAxisTitle: "gerações previstas", catAxisTitleFontSize: 12, catAxisTitleColor: HEX.dk1, catAxisTitleFontFace: "+mn-lt",
  });
  s.addText("No fim: 5 passos de Newton em h = 0 no melhor indivíduo (1 avaliação reservada)", {
    x: 0.5, y: 4.85, w: 9, h: 0.35, fontSize: 13, italic: true, color: C.text2, margin: 0, isTextBox: true,
  });
  s.addNotes("Passo 4 do roteiro (2:15-3:15). ε final = 1e-4; ε fica constante em 60% das geracoes e cai ate 85%.");
}

// ---------- 5. Demonstracao ----------
{
  const s = pres.addSlide({ masterName: "ESCURO" });
  titulo(s, "Demonstração ao vivo", C.background1);
  s.addText("Mude para o terminal e rode o comando abaixo", {
    x: 0.5, y: 1.05, w: 9, h: 0.4, fontSize: 18, color: C.accent2, bold: true, margin: 0, isTextBox: true,
  });
  s.addShape(pres.ShapeType.roundRect, { x: 0.5, y: 1.65, w: 9, h: 2.3, rectRadius: 0.08, fill: { color: C.text1 }, line: { color: C.accent6, width: 1 } });
  s.addText([
    { text: "> py -c \"from ga_grupo import ga; x,f,g,h=ga(20000,2,seed=0);", options: { breakLine: true } },
    { text: "  print('x =',x.round(4)); print('f =',round(f,3)); print('max|h| =',abs(h).max())\"", options: { breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 8 } },
    { text: "x = [-0.3333 -0.3333]", options: { color: "7FD6A5", breakLine: true } },
    { text: "f = 30.222", options: { color: "7FD6A5", breakLine: true } },
    { text: "max|h| = 1.72e-15", options: { color: "7FD6A5" } },
  ], { x: 0.8, y: 1.85, w: 8.4, h: 2.5, fontSize: 14, fontFace: "Courier New", color: C.background1, margin: 0, valign: "top", isTextBox: true, objectName: "Terminal" });
  s.addText("Saída esperada em verde (≈ 2 s). Se o terminal falhar, leia esta tela.  ·  21 testes pytest passam.", {
    x: 0.5, y: 4.2, w: 9, h: 0.4, fontSize: 13, color: C.background2, margin: 0, isTextBox: true,
  });
  s.addNotes("Passo 5 do roteiro (3:15-3:50). ACAO: alterne para o terminal (ja aberto na pasta do projeto, com o .venv ativo), cole o comando, aperte Enter, espere ~2 s, mostre a saida e volte aos slides.");
}

// ---------- 6. Resultados (tabela) ----------
{
  const s = pres.addSlide({ masterName: "CLARO" });
  titulo(s, "Resultados: 30 execuções por nvar");
  const cab = (t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, align: "center", fontSize: 13 } });
  const cel = (t, o) => ({ text: t, options: Object.assign({ align: "center", fontSize: 13, color: HEX.dk1 }, o || {}) });
  s.addTable([
    [cab("nvar"), cab("ncal"), cab("Sucesso"), cab("Critério"), cab("Mediana de f"), cab("Armadilhas")],
    [cel("2"), cel("20.000"), cel("80% (24/30)", { bold: true }), cel("≥ 60%  ✓"), cel("30,222"), cel("6/30")],
    [cel("5"), cel("50.000"), cel("80% (24/30)", { bold: true }), cel("≥ 30%  ✓"), cel("75,556"), cel("6/30")],
    [cel("10"), cel("100.000"), cel("63,3% (19/30)", { bold: true }), cel("bônus ≥ 20%  ✓"), cel("151,111"), cel("11/30")],
  ], { x: 0.5, y: 1.25, w: 9, colW: [0.9, 1.3, 1.9, 1.9, 1.7, 1.3], rowH: 0.45, border: { type: "solid", pt: 0.75, color: "C9D8D6" }, fill: { color: HEX.lt1 }, valign: "middle", objectName: "Tabela" });
  const stats = [
    ["30/30", "execuções viáveis em todos os nvar"],
    ["100%", "das falhas foram armadilhas"],
    ["≈ 1e-15", "max |h| após o refino de Newton"],
  ];
  stats.forEach(([n, t], i) => {
    const x = 0.5 + i * 3.05;
    s.addShape(pres.ShapeType.roundRect, { x, y: 3.5, w: 2.9, h: 1.5, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, shadow: SH() });
    s.addText(n, { x, y: 3.6, w: 2.9, h: 0.75, align: "center", fontSize: 36, bold: true, fontFace: "Cambria", color: C.accent1, margin: 0, isTextBox: true });
    s.addText(t, { x: x + 0.2, y: 4.35, w: 2.5, h: 0.55, align: "center", fontSize: 13, color: C.text1, margin: 0, valign: "top", isTextBox: true });
  });
  s.addNotes("Passo 6 do roteiro (3:50-5:00), primeira parte: leia a tabela e os 3 destaques.");
}

// ---------- 7. G1 ----------
{
  const s = pres.addSlide({ masterName: "CLARO" });
  titulo(s, "G1: o líder inviável sobe até o ótimo");
  s.addImage({ path: path.join(RES, "G1_convergencia.png"), x: 0.7, y: 1.2, w: 8.6, h: 8.6 * 630 / 1650, altText: "Convergência de f/nvar por fração do orçamento, para nvar 2, 5 e 10" });
  s.addText("nvar = 10 parte de f/nvar maior e só se aproxima de 15,111 perto do fim do orçamento.", {
    x: 0.7, y: 4.65, w: 8.6, h: 0.5, fontSize: 14, color: C.text1, margin: 0, isTextBox: true,
  });
  s.addNotes("Passo 6 do roteiro, segunda parte: comente o G1.");
}

// ---------- 8. G2 + G3 ----------
{
  const s = pres.addSlide({ masterName: "CLARO" });
  titulo(s, "G2 e G3: queda e dispersão com nvar");
  s.addImage({ path: path.join(RES, "G2_sucesso.png"), x: 0.5, y: 1.25, w: 3.1 * 825 / 630, h: 3.1, altText: "Taxa de sucesso por nvar" });
  s.addImage({ path: path.join(RES, "G3_boxplot.png"), x: 5.0, y: 1.25, w: 3.1 * 900 / 630, h: 3.1, altText: "Boxplot de f/nvar final por nvar" });
  s.addText("Medianas sobre o ótimo (15,111); a caixa de nvar = 10 já tem largura.", {
    x: 0.5, y: 4.65, w: 9, h: 0.4, fontSize: 14, color: C.text1, margin: 0, isTextBox: true,
  });
  s.addNotes("Passo 6 do roteiro, terceira parte: comente G2 e G3 e passe ao slide final.");
}

// ---------- 9. Conclusao ----------
{
  const s = pres.addSlide({ masterName: "ESCURO" });
  titulo(s, "Por que o resultado muda com nvar", C.background1);
  s.addText("0,333", { x: 0.5, y: 1.3, w: 3.6, h: 1.1, fontSize: 60, bold: true, fontFace: "Cambria", color: C.accent2, margin: 0, isTextBox: true });
  s.addText("diferença de f entre k = 0 e k = 1, por variável. O ruído das outras variáveis esconde esse sinal.", {
    x: 0.5, y: 2.45, w: 3.6, h: 1.4, fontSize: 15, color: C.background2, margin: 0, valign: "top", isTextBox: true,
  });
  s.addText([
    { text: "O sucesso exige acertar todos os genes ao mesmo tempo", options: { bullet: true, breakLine: true } },
    { text: "População maior compensa parte da dificuldade", options: { bullet: true, breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 8 } },
    { text: "Limitações", options: { bold: true, color: C.accent2, breakLine: true } },
    { text: "30 execuções: a taxa varia entre conjuntos de seeds", options: { bullet: true, breakLine: true } },
    { text: "O refino de Newton usa a forma das igualdades deste problema", options: { bullet: true } },
  ], { x: 4.5, y: 1.3, w: 5.0, h: 3.6, fontSize: 16, color: C.background1, margin: 0, valign: "top", paraSpaceAfter: 8, isTextBox: true });
  s.addText("Obrigado", { x: 0.5, y: 4.6, w: 3.6, h: 0.5, fontSize: 22, bold: true, fontFace: "Cambria", color: C.background1, margin: 0, isTextBox: true });
  s.addNotes("Passo 7 do roteiro (5:00-5:30). Termine dizendo obrigado.");
}

pres.writeFile({ fileName: OUT }).then(() => applyTheme(OUT, THEME)).then(() => console.log("ok", OUT));
