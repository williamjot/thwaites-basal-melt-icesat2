# Trilha de estudo

Cadernos para aprender os métodos deste repositório fazendo. Cada um tem exemplos resolvidos e
exercícios de código com conferência automática. Os dados são sintéticos, com resposta conhecida.

Ordem sugerida:

1. `01_fisica_e_matematica.ipynb` (9 exercícios): flutuação e sensibilidade da espessura, conservação de massa euleriana e lagrangiana, derretimento de uma parcela, Runge-Kutta de 2ª ordem, ruído da divergência, zona de flexão, derretimento pelo oceano, caixa euleriana e a área.
2. `02_estatistica.ipynb` (11 exercícios): ajuste de superfície, corte iterativo de resíduos, critérios de aceitação, média ponderada por faixa, jackknife por trilhas, diferenças pareadas, poder e menor mudança detectável, ajuste não linear de m(d), Monte Carlo com erro comum, Benjamini–Hochberg.
3. Os cadernos `00` a `11` da pasta acima, que aplicam esses métodos às tabelas reais do projeto.
4. Sensores (em preparação): como os instrumentos medem e de onde vêm os erros.

Como funciona cada exercício:

- a célula do exercício tem um esqueleto com `None` no lugar da resposta;
- a célula seguinte chama `confere(...)`, que responde "correto", "diferente do esperado" ou
  "ainda não resolvido";
- as soluções estão em `solucoes/`, com o mesmo nome do caderno.

Dependências: `numpy`, `pandas`, `matplotlib` e `scipy`. Abra os cadernos a partir desta pasta.
