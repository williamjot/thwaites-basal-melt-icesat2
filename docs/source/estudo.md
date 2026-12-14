# Trilha de estudo

Cadernos para aprender os métodos fazendo. Cada um tem exemplos resolvidos e exercícios de código
com conferência automática; os dados são sintéticos, com resposta conhecida.

1. **Física e matemática**: flutuação e sensibilidade da espessura, conservação de massa euleriana
   e lagrangiana, derretimento de uma parcela, Runge-Kutta de 2ª ordem, ruído da divergência, zona
   de flexão, derretimento pelo oceano, caixa euleriana e a área.
2. **Estatística**: ajuste de Meng, corte iterativo de resíduos, critérios de aceitação, média
   ponderada por faixa, jackknife por trilhas, diferenças pareadas, poder e menor mudança detectável,
   ajuste não linear de m(d), Monte Carlo com erro comum, Benjamini–Hochberg.

Cada exercício tem um esqueleto com `None` no lugar da resposta, seguido de uma célula que chama
`confere(...)`. As soluções estão numa [seção separada](solucoes).

```{toctree}
:maxdepth: 1

estudo/01_fisica_e_matematica
estudo/02_estatistica
```
