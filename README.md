# Moda Masculina: robô de ofertas no WhatsApp

Feito a partir do código do Bolso Feliz, em repositório próprio. Publica só **moda masculina**
(roupas, calçados e acessórios) e **perfume masculino** da Shopee.

O robô nasce **desligado** (`"modo": "teste"` no `settings.json`).

## Ligar pela primeira vez

1. Em **Settings → Secrets and variables → Actions**, crie os segredos:

   | Nome | Valor |
   | --- | --- |
   | `SHOPEE_APP_ID` | o mesmo do Bolso Feliz |
   | `SHOPEE_APP_SECRET` | o mesmo do Bolso Feliz |
   | `UAZAPI_INSTANCE_TOKEN` | o mesmo do Bolso Feliz, se for o mesmo número |
   | `WHATSAPP_GROUP_ID` | **ID do grupo novo**. Não use o do Bolso Feliz |
   | `GROQ_API_KEY` | opcional: a mesma do Bolso Feliz |

2. Em **Actions → Checar nichos → Run workflow**, veja quantos produtos cada nicho traz. Não envia nada.
3. Em **Actions → Moda Masculina → Run workflow → testar**, veja uma mensagem pronta. Não envia nada.
4. Troque `"modo": "teste"` por `"modo": "automatico"` no `settings.json`.
5. Em **Actions → Plantao → Run workflow**, ligue o plantão. Ele se renova sozinho.

O repositório precisa ser **público**, como o do Bolso Feliz: o plantão fica ligado o dia todo e
passaria da cota grátis de minutos de um repositório privado. Os segredos continuam escondidos.

## Mudar

- Horário, ritmo e filtros de preço, nota e vendas: `settings.json`.
- Palavras de busca e quantas vezes cada nicho sai: `apps/api/rodizio.py`.
- O que pode ou não entrar no grupo: `apps/api/modules/pipeline/perfil.py`.
- Assinatura das mensagens: `BRAND` em `apps/api/modules/copywriter/writer.py`.
- Mercado Livre: links em `data/mercadolivre.json` e `"ativo": true`. Esses links são escolhidos à mão
  e não passam pelo filtro.

## Pausar

Volte para `"modo": "teste"` no `settings.json`.

## Relatório de vendas

A conta da Shopee é a mesma, então os nichos daqui começam com `masc` nos links. O relatório deste robô
ignora as vendas do Bolso Feliz. O do Bolso Feliz ainda pode contar uma venda daqui pelo nome do produto.
