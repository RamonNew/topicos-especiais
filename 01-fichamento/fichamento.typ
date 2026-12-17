// Fichamento — Ramon de Holanda Nascimento (PPComp/Ifes)
// Compilar: typst compile fichamento.typ
#let autor = "Ramon de Holanda Nascimento"
#let data = "1 de novembro de 2026"

#set document(title: "Fichamento", author: autor)
#set page(paper: "a4", margin: (x: 2.3cm, y: 2.2cm))
#set text(font: ("New Computer Modern", "Libertinus Serif"), size: 11pt, lang: "pt", region: "br")
#set par(justify: true, leading: 0.65em)
#show heading.where(level: 2): it => block(above: 1.4em, below: 0.6em, text(size: 12.5pt, weight: "bold", it.body))

#let ficha(referencia, tema, objetivo, resumo, citacao, comentario) = [
  #text(size: 20pt, weight: "bold")[Fichamento] \
  #text(size: 11pt)[#autor #h(0.4em)·#h(0.4em) #data]
  #v(0.6em)
  == Referência
  #referencia
  == Tema
  #tema
  == Objetivo
  #objetivo
  == Resumo
  #resumo
  == Citação importante
  #pad(left: 1.5em, right: 1.5em, text(style: "italic", citacao))
  == Comentário
  #comentario
]

// ---------------------------------------------------------------------------------------------------------
#ficha(
  [HOU, X.; ZHAO, Y.; LIU, Y.; YANG, Z.; WANG, K.; LI, L.; LUO, X.; LO, D.; GRUNDY, J.; WANG, H. Large Language
  Models for Software Engineering: A Systematic Literature Review. *ACM Transactions on Software Engineering and
  Methodology*, v. 33, n. 8, 2024. Disponível em: https://arxiv.org/abs/2308.10620.],
  [Revisão sistemática do uso de grandes modelos de linguagem (LLMs) na engenharia de software (LLM4SE).],
  [Organizar o conhecimento disperso sobre LLMs em engenharia de software a partir de quatro questões de pesquisa:
  que modelos são usados, como os dados são obtidos e tratados, como os modelos são adaptados e avaliados, e em que
  tarefas de engenharia de software eles produziram bons resultados.],
  [A revisão cobre 395 trabalhos publicados entre 2017 e o início de 2024. Os modelos são agrupados pela
  arquitetura (apenas codificador, codificador-decodificador e apenas decodificador), e o levantamento mostra a
  migração da área para os modelos apenas decodificadores, como os da família GPT e os modelos abertos de código.
  Na parte de dados, os autores mostram que a maioria dos estudos usa repositórios públicos de código e texto e
  que a forma de representar a entrada (código, texto ou ambos) influencia o resultado. Na adaptação, convivem o
  ajuste fino, inclusive com técnicas que treinam poucos parâmetros, e a engenharia de _prompts_. As tarefas são
  distribuídas pelas fases do ciclo de vida: a maior parte dos trabalhos está em desenvolvimento e manutenção
  (geração de código, sumarização, reparo de programas), e poucos tratam de requisitos, projeto e gestão. No fim,
  o artigo lista os desafios em aberto: tamanho e custo dos modelos, dependência e vazamento de dados, pouca
  interpretabilidade e avaliação pouco confiável.],
  ["We select and analyze 395 research papers from January 2017 to January 2024" (p. 1)],
  [O artigo é útil como mapa: as tabelas que cruzam tarefas, modelos e métricas permitem localizar rapidamente o
  que já foi feito. Na minha pesquisa, que reimplementa em Python o método Θ-IPOD de detecção de _outliers_
  (She e Owen, 2011), originalmente disponível em R, o ponto mais próximo é o de tradução e geração de código: um
  LLM pode acelerar a passagem do código R e das equações do artigo para NumPy, mas a revisão deixa claro que a
  avaliação dessas saídas costuma ser fraca. Por isso, no meu trabalho, o código gerado só é aceito depois de
  testes automatizados e da reprodução das tabelas de mascaramento e _swamping_ do artigo original. A discussão
  sobre vazamento de dados também me interessa por outro motivo: no benchmark, separo amostras de treino
  contaminadas e de teste limpas, justamente para que a métrica de predição não seja otimista. A limitação do
  texto é a de toda revisão muito ampla: cobre muito e aprofunda pouco cada tarefa.],
)

#pagebreak()
#ficha(
  [WANG, J.; HUANG, Y.; CHEN, C.; LIU, Z.; WANG, S.; WANG, Q. Software Testing with Large Language Models:
  Survey, Landscape, and Vision. *IEEE Transactions on Software Engineering*, v. 50, n. 4, p. 911--936, 2024.
  Disponível em: https://arxiv.org/abs/2307.07221.],
  [Uso de LLMs no teste de software.],
  [Levantar como os LLMs têm sido usados no teste de software, tanto do ponto de vista das atividades de teste
  quanto do modo de usar o modelo, e apontar desafios e oportunidades de pesquisa.],
  [O levantamento analisa 102 estudos. Do lado do teste, os LLMs aparecem principalmente nas fases intermediárias
  e finais: geração de testes unitários, geração de oráculos, geração de entradas para teste de sistema (como
  aplicativos móveis e _fuzzing_), análise de _bugs_, depuração e reparo de programas. Atividades do início do
  ciclo, como o planejamento de testes, quase não aparecem. Do lado do modelo, os estudos se dividem entre ajuste
  fino ou pré-treino e uso direto por _prompts_, com variações como cadeia de raciocínio e interação em várias
  rodadas. Um achado recorrente é que os melhores resultados vêm da combinação do LLM com técnicas clássicas, como
  teste de mutação, teste diferencial e análise de programas. Os autores fecham com os problemas em aberto:
  cobertura, oráculo de teste, avaliação rigorosa (incluindo a contaminação dos dados de treino do modelo) e
  aplicação em sistemas reais.],
  ["It analyzes 102 relevant studies that have used LLMs for software testing" (p. 1)],
  [Gostei da organização em duas perspectivas, que facilita encontrar trabalhos parecidos. O ponto que mais se
  liga à minha pesquisa é o problema do oráculo. Num método estatístico como o Θ-IPOD, um teste que só verifica
  se o código executa não diz nada sobre a correção do resultado. A solução que adotei é criar oráculos
  conhecidos: (i) propriedades que o algoritmo precisa satisfazer, por exemplo, a limiarização rígida zera os
  valores abaixo do limiar, e, se os _outliers_ forem identificados corretamente, os coeficientes coincidem com os
  do MQO ajustado só nas observações normais; e (ii) contaminação controlada de uma base real (California
  Housing), em que eu sei exatamente quais observações são _outliers_ e posso medir o mascaramento, o _swamping_
  e a detecção conjunta. A geração de testes unitários assistida por LLM pode ajudar a aumentar a cobertura da
  biblioteca, desde que os testes gerados sejam revisados, como o próprio artigo recomenda.],
)

#pagebreak()
#ficha(
  [FAN, A.; GOKKAYA, B.; HARMAN, M.; LYUBARSKIY, M.; SENGUPTA, S.; YOO, S.; ZHANG, J. M. Large Language Models
  for Software Engineering: Survey and Open Problems. In: *IEEE/ACM International Conference on Software
  Engineering: Future of Software Engineering (ICSE-FoSE)*, 2023. Disponível em: https://arxiv.org/abs/2310.03533.],
  [Panorama da engenharia de software com LLMs e de seus problemas em aberto.],
  [Apresentar o estado da arte dos LLMs nas atividades de engenharia de software e definir os desafios técnicos e
  as questões de pesquisa que ainda precisam de resposta.],
  [O texto percorre as principais atividades da engenharia de software: requisitos e projeto, geração e
  complementação de código, teste, manutenção, reparo de programas, desempenho, documentação, análise de software,
  interação humano-computador e educação. O argumento central é que as propriedades emergentes dos LLMs trazem
  novidade e criatividade, mas também respostas incorretas (alucinações) e não determinismo. A engenharia de
  software tem uma vantagem em relação a outras áreas: o código pode ser executado e testado, o que dá uma forma
  automática de verificar o que o modelo produz. Daí a defesa de técnicas híbridas, que combinam o LLM com
  teste automatizado, busca (SBSE) e análise estática para descartar as soluções erradas. O artigo também discute
  reprodutibilidade, contaminação de dados de avaliação e lista problemas em aberto em cada atividade.],
  ["Our survey reveals the pivotal role that hybrid techniques (traditional SE plus LLMs) have to play" (p. 1)],
  [É o texto mais crítico dos quatro: em vez de só catalogar trabalhos, explica por que a engenharia de software
  pode usar LLMs com segurança, desde que exista verificação automática. Concordo com essa posição e ela orienta
  o meu fluxo de trabalho. Na dissertação, uso um assistente de código com _skills_ e agentes especializados
  para rodar o benchmark, analisar os resultados e conferir os números citados no texto. Nenhuma saída do modelo
  entra na dissertação sem passar por um portão: os números são conferidos contra os CSV gerados pelo código, e as
  conclusões são aprovadas por mim. O alerta sobre não determinismo também vale para os próprios métodos que
  comparo: o RANSAC é estocástico, e por isso o benchmark usa sementes registradas e 30 rodadas por cenário. Como
  ressalva, parte do panorama já envelheceu, dada a velocidade da área, o que os próprios autores reconhecem.],
)

#pagebreak()
#ficha(
  [HE, J.; TREUDE, C.; LO, D. LLM-Based Multi-Agent Systems for Software Engineering: Literature Review, Vision
  and the Road Ahead. *ACM Transactions on Software Engineering and Methodology*, v. 34, n. 5, 2025. Disponível
  em: https://arxiv.org/abs/2404.04834.],
  [Sistemas multiagentes baseados em LLMs aplicados à engenharia de software.],
  [Revisar como sistemas com vários agentes baseados em LLMs vêm sendo usados no ciclo de vida do software e
  propor uma agenda de pesquisa para torná-los mais autônomos, escaláveis e confiáveis.],
  [O ponto de partida é que um único agente tem dificuldade com problemas reais de software, que exigem
  conhecimentos variados. Em sistemas multiagentes, agentes com papéis diferentes (analista, programador,
  testador, revisor) dividem a tarefa, discutem e conferem o trabalho uns dos outros, o que aumenta a robustez. A
  revisão organiza os trabalhos por fase (requisitos, geração de código, garantia de qualidade, manutenção e
  desenvolvimento de ponta a ponta), com exemplos como ChatDev e MetaGPT, que simulam uma equipe de
  desenvolvimento. Os autores também fazem dois estudos de caso com _frameworks_ atuais para mostrar o que eles já
  conseguem e onde falham. A agenda proposta tem duas etapas: primeiro, melhorar a capacidade de cada agente
  (papéis mais especializados); depois, melhorar a cooperação entre agentes e com os humanos, incluindo
  escalabilidade e segurança.],
  ["we perform two case studies to demonstrate the effectiveness of state-of-the-art LMA frameworks" (p. 1)],
  [É o texto que mais olha para o futuro e o que tem relação mais direta com o modo como organizei o trabalho
  prático da dissertação. Separei o ciclo de um experimento em etapas com papéis distintos: uma _skill_ propõe e
  implementa a alteração, outra roda o benchmark e acompanha a execução, um agente analista calcula as tabelas e
  os testes, um agente redator escreve o trecho da dissertação e um agente conferente verifica, número a número,
  se o texto bate com os CSV. A separação de papéis reduz o risco de um único agente "confirmar a si mesmo". Ao
  mesmo tempo, concordo com a cautela dos autores: boa parte das evidências ainda vem de tarefas de laboratório.
  Em pesquisa estatística, autonomia sem controle humano é arriscada; por isso, as decisões de método e a
  aprovação das conclusões continuam comigo.],
)
