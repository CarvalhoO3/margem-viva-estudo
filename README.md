# Margem Viva: um produto que construí de ponta a ponta

![Margem Viva: a tela de precificação com 3 dos 6 anúncios dando prejuízo e a curva ABC no celular, ao lado de 240 testes passando e 31 testes das regras de acesso](img/capa.webp)

**O que é:** a Margem Viva mostra ao vendedor do Mercado Livre quais anúncios dão lucro e quais dão prejuízo, e quais produtos fazem o faturamento da loja (curva ABC).

**Número conferido:** 240 testes automatizados, todos passando (209 de cálculo, integração e telas, mais 31 das regras de acesso do banco, rodados no emulador do Firebase em 10/12/2026).

**[Ver o estudo de caso](https://carvalhoo3.github.io/margem-viva-estudo/)** · [Site da Margem Viva](https://margem-viva.web.app) · [English version](README.en.md)

![Tela Anúncios e precificação com o filtro Abaixo da margem: três anúncios de exemplo com lucro por unidade negativo](img/precificacao-abaixo-da-margem.webp)

*Print do app rodando no meu computador (emulador do Firebase), com os dados de exemplo do próprio app.*

A Margem Viva é um produto meu. O código é privado: este repositório mostra a arquitetura, as decisões e os testes, sem código, sem chaves, sem e-mails e sem dados de lojas.

## O problema

Quem vende no Mercado Livre vê o faturamento, mas não vê com facilidade quanto sobra em cada anúncio depois de custo, frete, tarifa e imposto. Um anúncio pode vender bem e dar prejuízo em cada venda. E, numa loja com muitos produtos, poucos costumam responder pela maior parte do faturamento.

## O que o produto faz

| Tela | O que mostra |
| --- | --- |
| Curva ABC | Produtos que somam 80% do faturamento (A), até 95% (B) e o resto (C); exporta para Excel |
| Anúncios e precificação | Lucro e margem de cada anúncio e o preço que chega na margem desejada |
| Promoções com margem | Quanto sobra em cada promoção oferecida pelo Mercado Livre |
| Alertas de anúncios | Sem estoque, pausado, em moderação, com prejuízo ou abaixo da margem, o mais urgente primeiro |
| Nota dos anúncios | A nota de qualidade que o Mercado Livre dá a cada anúncio |
| Métricas e publicidade | Vendas, visitas, conversão e retorno das campanhas de Ads |
| Projeção de vendas | Onde a conta está, meta da semana e plano de ações tirado dos próprios dados |
| Pesquisas e anúncios | Pedidos de pesquisa de mercado e de anúncio pronto, com publicação no Mercado Livre |

Conta usada em todas as telas de lucro: `lucro = preço − custo − extras − frete − tarifa − imposto` e `margem = lucro ÷ preço`. A publicidade fica fora dessa conta. A curva ABC usa a receita dos produtos depois dos reembolsos: não é lucro.

### O que cada marketplace tem hoje

| Marketplace | Curva ABC pela planilha | Conexão direta com a loja | Outras telas |
| --- | --- | --- | --- |
| Mercado Livre | Sim | Sim | Todas |
| Shopee | Sim | Programada, falta testar com loja real | Ainda não |
| TikTok Shop | Sim | Programada, falta testar com loja real | Ainda não |
| Amazon | Sim | Programada, falta testar com loja real | Ainda não |

Shopee, TikTok Shop e Amazon entraram em 13/11/2026. A conexão desses três foi escrita a partir da documentação de cada um e só pode ser conferida com loja real depois que o aplicativo for aprovado por eles.

## Como foi construído

```mermaid
flowchart LR
    N["Navegador do vendedor<br/>app em JavaScript<br/>curva ABC e lucro (core.js)"]
    H["Firebase Hosting<br/>entrega o site"]
    A["Firebase Auth<br/>login e e-mail"]
    F["Firestore<br/>dados com regras por cliente"]
    T["Tokens e segredos<br/>sem leitura pelo navegador"]
    W["Cloudflare Worker<br/>confere o login, guarda tokens"]
    ML["API do Mercado Livre<br/>OAuth com PKCE, só leitura"]
    O["Shopee, TikTok Shop, Amazon<br/>falta testar com loja real"]
    N --> H
    N --> A
    N --> F
    N -- "pedidos, página por página" --> W
    W -- "conta de serviço restrita" --> F
    F -.- T
    W --> ML
    W -.-> O
```

| Parte | Tecnologia |
| --- | --- |
| Interface | JavaScript, HTML e CSS, empacotados com esbuild; Excel com ExcelJS |
| Login | Firebase Auth (e-mail e senha, confirmação de e-mail, recuperação de senha) |
| Dados e isolamento | Firestore com regras de segurança |
| Servidor | Cloudflare Worker: confere o login do Firebase, guarda os tokens, fala com os marketplaces; KV para fotos; rotina diária agendada |
| Integração | API do Mercado Livre com OAuth e PKCE |

### Decisões que fazem diferença no resultado

1. **Um só lugar para a conta da curva ABC.** Planilha ou pedidos da conta conectada passam pela mesma função, e os valores são somados em centavos.
2. **Relatório gravado em partes.** Cada documento do Firestore aceita até 1 MiB. A análise vai em partes de até ~600 KB, e o documento principal só é gravado depois da última. As regras recusam um relatório sem todas as partes.
3. **Falhou uma página, não salva nada.** Os pedidos chegam página por página; se qualquer página falhar, a análise inteira é cancelada.
4. **Pedido repetido conta uma vez.** A contagem usa o ID do pedido. Cancelado, devolvido ou sem pagamento sai da conta; reembolso parcial desconta só o valor devolvido.
5. **Planilha de qualquer marketplace.** O app reconhece as colunas dos relatórios de vendas do Mercado Livre, da Shopee, do TikTok Shop e da Amazon e deixa ajustar à mão (até 10 MB e 50 mil linhas por aba).
6. **Dado do banco tratado como não confiável.** Ao abrir uma análise, cada número é conferido de novo antes de ir para a tela.

## Segurança e qualidade

- **Tokens e segredos só no servidor.** Tokens das lojas e a chave do aplicativo ficam em coleções sem nenhuma regra de leitura. Só o Worker acessa, com uma conta de serviço que só tem permissão no banco.
- **Isolamento por cliente.** As regras do Firestore liberam cada loja, análise, custo e meta só para o dono e para a equipe.
- **Conexão só de leitura.** A autorização padrão com o Mercado Livre pede só leitura; a escrita é pedida à parte, apenas para a publicação de anúncio.
- **OAuth com PKCE.** Código de uso único, estado guardado só como hash, conexão concluída pelo mesmo navegador e usuário que começaram.
- **O servidor confere tudo.** Login do Firebase validado em cada chamada, só a origem do site, tamanho do pedido limitado, fotos limitadas a 300 por minuto por IP.
- **Dados que somem quando devem.** Excluir um cliente apaga login, perfil, conexão e dados; uma rotina diária apaga o registro mínimo de contas excluídas há mais de 6 meses.

### Testes (rodados em 10/12/2026)

| Arquivo | O que confere | Testes |
| --- | --- | ---: |
| ui | Telas num navegador simulado (jsdom): importação, Excel, filtros, demonstração | 66 |
| worker | Servidor: login, conexão, pedidos, publicação sem duplicar, exclusão de cliente | 64 |
| rules | Regras do Firestore no emulador: quem lê e quem grava cada coleção | 31 |
| pricing | Lucro, margem, preço sugerido, médias pesadas pelas vendas | 24 |
| core | Planilha, números em formato brasileiro, curva ABC, relatório em partes | 19 |
| insights | Alertas, nota, promoções e métricas | 14 |
| ml | Pedidos do Mercado Livre: paginação, reembolso, falha que cancela tudo | 11 |
| projection | Semanas, metas e plano de ações | 11 |
| **Total** | Todos passaram | **240** |

Ferramentas de teste: `node:test`, jsdom e o emulador do Firebase com `@firebase/rules-unit-testing`.

## O que aprendi

- **Regra de acesso também é código.** Sem teste no emulador, eu só saberia de um erro nas regras quando alguém visse o dado errado.
- **Resultado pela metade é pior que erro.** Um faturamento incompleto parece certo; por isso a análise só é salva quando tudo chegou.
- **Limite da plataforma muda o desenho.** O teto de 1 MiB por documento levou ao relatório em partes; o limite de 15 dias por consulta nas APIs dos novos marketplaces levou à busca em janelas.
- **Duas abas podem renovar o mesmo token.** A renovação do acesso ao Mercado Livre ganhou uma trava curta, para duas chamadas ao mesmo tempo não estragarem a conexão.

## Próximos passos

1. Testar a conexão com Shopee, TikTok Shop e Amazon com loja real, assim que os aplicativos forem aprovados.
2. Levar precificação, alertas, nota, métricas, projeção e promoções para esses marketplaces.
3. Rodar os 240 testes sozinhos no GitHub a cada mudança (hoje rodam no meu computador).
4. Medir o uso: quantas análises são feitas e onde as pessoas param.

## Números do projeto

- 46 commits, de 14/10/2026 a 23/11/2026.
- Cerca de 3.400 linhas de JavaScript no app e no servidor (contagem de linhas dos arquivos `src/` e `worker/src/`).

## Sobre os prints

Os prints foram tirados do app rodando no meu computador, com o emulador do Firebase e uma conta de teste que só existe no emulador. A curva ABC usa uma planilha de exemplo que montei com 15 produtos fictícios; a tela de precificação usa os dados de exemplo do próprio app. Nenhum print é do site em produção com login.

A capa acima, a imagem do post e a prévia do link (`og.png`) são geradas por `previews/gerar_previews.py`, só com esses prints e com números desta página.

---

Luan Carvalho · [portfólio](https://carvalhoo3.github.io/) · [GitHub](https://github.com/CarvalhoO3)
