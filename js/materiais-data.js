/* =========================================================================
   Fisiologia Vegetal — material prático recomendado por módulo
   -------------------------------------------------------------------------
   Cada item abre uma BUSCA na Amazon (com o tag de associado definido em
   js/livros-data.js). Para apontar para um produto específico, preencha
   "asin" (10 caracteres) ou "link" (URL completa).

   Campos:
     id       -> identificador único
     nome     -> nome do tipo de material
     tipo     -> ícone: "medidor", "luz", "lupa", "semente", "kit", "vidraria"
     busca    -> termo de busca usado no link
     nota     -> para que serve no estudo deste tema
     paginas  -> módulos onde aparece ("geral" = todos)
   ========================================================================= */

window.MATERIAIS = [
  { id: "umidade-solo", nome: "Medidor de umidade do solo", tipo: "medidor", busca: "medidor de umidade do solo",
    nota: "Acompanhe o solo secando e relacione com a murcha: é o potencial hídrico caindo na prática.", paginas: ["01-agua"] },
  { id: "balanca-precisao", nome: "Balança de precisão (0,01 g)", tipo: "medidor", busca: "balança de precisão 0,01g",
    nota: "Para o experimento clássico de osmose: pese cilindros de batata antes e depois de soluções de sacarose.", paginas: ["01-agua"] },
  { id: "microscopio-usb", nome: "Microscópio digital USB", tipo: "lupa", busca: "microscópio digital usb",
    nota: "Veja estômatos abertos e fechados na epiderme de uma folha, direto no computador ou no celular.", paginas: ["02-estomatos"] },
  { id: "laminas", nome: "Lâminas e lamínulas", tipo: "vidraria", busca: "lâminas e lamínulas para microscopia",
    nota: "Para montar a impressão da epiderme com esmalte incolor e contar estômatos.", paginas: ["02-estomatos"] },
  { id: "ph-ec", nome: "Medidor de pH e condutividade (EC)", tipo: "medidor", busca: "medidor de ph e ec digital hidroponia",
    nota: "pH define a disponibilidade dos nutrientes; EC mede a concentração da solução nutritiva.", paginas: ["03-nutricao"] },
  { id: "kit-hidroponia", nome: "Kit de hidroponia para iniciantes", tipo: "kit", busca: "kit hidroponia iniciante",
    nota: "Cultive sem solo e provoque deficiências de propósito, retirando um nutriente por vez.", paginas: ["03-nutricao"] },
  { id: "solucao-nutritiva", nome: "Solução nutritiva para hidroponia", tipo: "kit", busca: "solução nutritiva hidroponia",
    nota: "Macro e micronutrientes já balanceados, para comparar com soluções incompletas.", paginas: ["03-nutricao"] },
  { id: "refratometro", nome: "Refratômetro de Brix", tipo: "medidor", busca: "refratômetro brix",
    nota: "Mede o teor de açúcar em frutos e seiva: compare fonte e dreno, ou frutos de ramos anelados.", paginas: ["04-floema"] },
  { id: "luximetro", nome: "Luxímetro digital", tipo: "medidor", busca: "luxímetro digital",
    nota: "Meça a luz em sol pleno e sob o dossel e localize a planta na curva de resposta à luz.", paginas: ["05-fotossintese", "08-luz"] },
  { id: "led-grow", nome: "Lâmpada LED de cultivo (espectro completo)", tipo: "luz", busca: "lâmpada led grow full spectrum",
    nota: "Controle intensidade e qualidade da luz em casa para testar saturação e estiolamento.", paginas: ["05-fotossintese", "08-luz"] },
  { id: "termo-higrometro", nome: "Termo-higrômetro digital", tipo: "medidor", busca: "termo-higrômetro digital",
    nota: "Temperatura e umidade do ar governam respiração, transpiração e déficit de pressão de vapor.", paginas: ["06-respiracao", "10-estresse", "02-estomatos"] },
  { id: "sementes-germinacao", nome: "Sementes para germinação", tipo: "semente", busca: "sementes feijão milho girassol para plantio",
    nota: "Sementes amiláceas e oleaginosas germinando mostram a mobilização de reservas e a respiração intensa.", paginas: ["06-respiracao", "09-tropismos"] },
  { id: "enraizador", nome: "Hormônio enraizador (AIB)", tipo: "kit", busca: "hormônio enraizador AIB estacas",
    nota: "Auxina sintética em ação: compare estacas tratadas e não tratadas.", paginas: ["07-hormonios"] },
  { id: "tesoura-poda", nome: "Tesoura de poda", tipo: "kit", busca: "tesoura de poda",
    nota: "Corte o ápice e observe as gemas laterais brotarem: dominância apical quebrada.", paginas: ["07-hormonios"] },
  { id: "timer-tomada", nome: "Temporizador digital de tomada", tipo: "luz", busca: "temporizador digital de tomada",
    nota: "Programe dias curtos e longos, ou uma interrupção da noite, para ver o fotoperiodismo.", paginas: ["08-luz"] },
  { id: "placas-petri", nome: "Placas de Petri", tipo: "vidraria", busca: "placas de petri",
    nota: "Germine sementes em papel úmido, vire a placa e acompanhe a raiz se reorientar pela gravidade.", paginas: ["09-tropismos"] },
  { id: "bandeja-germinacao", nome: "Bandeja de germinação", tipo: "semente", busca: "bandeja de germinação com tampa",
    nota: "Muitas plântulas iguais para experimentos de fototropismo com luz lateral.", paginas: ["09-tropismos"] },
  { id: "condutivimetro-solo", nome: "Medidor de salinidade do solo (EC)", tipo: "medidor", busca: "medidor de condutividade elétrica do solo",
    nota: "Quantifique o estresse salino antes de aparecerem os sintomas nas folhas.", paginas: ["10-estresse"] },
  { id: "sombrite", nome: "Tela de sombreamento", tipo: "kit", busca: "tela de sombreamento sombrite 50%",
    nota: "Reduza a radiação e compare plantas de sol e de sombra sob calor e luz excessiva.", paginas: ["10-estresse"] },
  { id: "caderno-lab", nome: "Caderno de laboratório", tipo: "kit", busca: "caderno de laboratório capa dura quadriculado",
    nota: "Registrar data, tratamento e medida é o que transforma observação em experimento.", paginas: ["inicio"] },
  { id: "lupa-bolso", nome: "Lupa de bolso (30x)", tipo: "lupa", busca: "lupa de bolso 30x",
    nota: "Para tricomas, estômatos grandes e nervuras, em qualquer aula de campo.", paginas: ["inicio"] }
];
