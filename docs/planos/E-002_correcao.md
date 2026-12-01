# E-002 — Plano de correção: webservice segundo o WSDL

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` (Fase 0, detetado pela sessão principal e pelas leituras L3 e L4).

## 1. Confirmação

**Confirmado** pela leitura direta de `docs/webservice/catalogoEE3A77.wsdl`:

| MEGA_PROMPT | WSDL (linha) |
|---|---|
| §4.6: método de submissão `CarregarFicheiro` / "Submeter Ficheiro", que "recebe `Ficheiro` (array de bytes)" | `Submeter_Ficheiro` (73, 111) com `Ano` (`s:int`, `minOccurs="1"`), `TipoFicheiro`, `Periodo`, `DesignacaoFicheiro` (`s:string`) e `Documento` (`s:base64Binary`) (5–15). Não existe `Ficheiro` |
| §4.6: consulta `ObterEstadoFicheiro` / `Obter_RelatorioDoFicheiroSubmetido`, que "recebe `Id_Ficheiro` e devolve o estado, o nome e o XML do relatório" | `Obter_RelatorioDoFicheiroSubmetido(IdentificadorDoFicheiro)` (31–37, 90); devolve um DataSet (`s:schema` + `s:any`, 41–48) com "Resultado, EstadoDoFicheiro, NomeDoFicheiro, Relatorio, Mensagem" (93–102) |
| §4.6: "Web Services Enhancements 2.0"; §7.1: "`zeep` com cabeçalho WS-Security `UsernameToken`" | Cabeçalho SOAP próprio `AuthUser` (`UserName`, `Password`, `s:anyAttribute`) como `soap:header` nas duas operações (23–30, 114, 124); nenhuma política WS-Security |
| §4.6: `https://ws.s3cp.unileo.gov.pt/catalogoEE3A77.asmx` | `soap:address location="http://ws.s3cp.unileo.gov.pt/catalogoEE3A77.asmx"` (156, 159) |

E ainda: a Norma Técnica 1/2017 (p. 5, pt 18.6) indica `https://wservfin.dgo.pt/S3CP/Dados/Consultas.asmx?WSDL` e `…/Atualizacao.asmx?WSDL` (L4 C1); os anexos dos requisitos de 2017 registam a mudança de endereço em 2018 (L3 2.6). O WSDL atual tem a versão "S3CP_IDC_WS_C1_V1.0.22.20240314_1242" (75, 92).

## 2. Causa

O §4.6 transcreve os documentos de requisitos (2017 p. 52–53; 2026 p. 47–49), e estes copiam um texto antigo sem o atualizar: usam cinco nomes para dois métodos e descrevem um parâmetro que já não existe (L1 2.8; L3 2.6, W1 a W12). O serviço real é o que o WSDL de março de 2024 descreve. A hipótese do §7.1 foi escrita antes de haver WSDL no projeto. O próprio §4.6 já dizia "O WSDL é que manda"; faltava tê-lo.

## 3. Outros sítios afetados pela mesma causa

| Onde | Texto |
|---|---|
| MEGA_PROMPT §4.6 | Todos os pontos sobre métodos, parâmetros, retorno e endereço |
| MEGA_PROMPT §7.1 | "ponto de partida: `zeep` com cabeçalho WS-Security `UsernameToken`" |
| MEGA_PROMPT §7.4 | "`ENVIADO` (com `Id_Ficheiro`)" |
| MEGA_PROMPT §8.6 | "guarda o `Id_Ficheiro` de imediato" |
| MEGA_PROMPT §11, pergunta 7 | "Posso descarregar o WSDL?" (já descarregado) |
| CLAUDE.md, "Arquitetura — Envio" | "Guarda-se o `Id_Ficheiro`" |
| CLAUDE.md, "Fontes de verdade" | Não lista o WSDL |

## 4. Correção

**No `PLANO.md` (feito pelo planeador):** 2.6 (tabela de factos do WSDL, com linhas); 2.11 (§7.4); 3.2 (texto atual, facto corrigido, evidência, proposta); DT-01 (cliente SOAP sem `zeep`, com alternativa); Fase 5, T5.1 a T5.6 (contrato pelo WSDL; `https://` obrigatório por configuração; nunca o `soap:address` do WSDL; guia do modo real). `DUVIDAS.md`: D-43 a D-47 e P-20, que substitui a pergunta 7 do §11.

**No `CLAUDE.md` (criador):** `docs/planos/F0_revisao_CLAUDE.md`, passos 2 (linha do WSDL nas fontes), 3 (identificador devolvido por `Submeter_Ficheiro`) e 10 (ponto "Webservice (Fase 0)").

**No MEGA_PROMPT (proposta à pessoa):** os textos de `docs/PLANO.md`, secção 3.2, para o §4.6, o §7.1, o §7.4, o §8.6 e a pergunta 7 do §11.

## 5. Verificação (validador)

1. `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\webservice\catalogoEE3A77.wsdl -Pattern 'name="(Ano|TipoFicheiro|Periodo|DesignacaoFicheiro|Documento|IdentificadorDoFicheiro|UserName|Password)"'` devolve os 8 elementos; confere que `docs/PLANO.md`, secção 2.6, os nomeia pela mesma ordem e com os mesmos tipos, e que diz `http://` no `soap:address`.
2. `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md -SimpleMatch -Pattern 'UsernameToken'` só devolve linhas que citam o MEGA_PROMPT (tabela 2.6, coluna "MEGA_PROMPT", e secção 3.2, "Texto atual"); nenhuma linha o apresenta como facto.
3. Depois do F0: `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\CLAUDE.md -SimpleMatch -Pattern 'Id_Ficheiro'` não devolve nada; `… -Pattern 'AuthUser'` devolve 1 linha; `… -Pattern 'catalogoEE3A77.wsdl'` devolve pelo menos 2 linhas (fontes e armadilhas).
4. `docs/PLANO.md`, T5.2: exige `https://` e proíbe o uso do `soap:address`; T5.1: o teste de contrato valida contra o esquema do WSDL local.
5. O WSDL não voltou a ser descarregado nem foi alterado: `Get-Item C:\Dev\EDIA\SNC-AP_Report\docs\webservice\catalogoEE3A77.wsdl` mostra 9827 bytes e data de modificação 28/11/2026 21:08:09, e `Get-FileHash -Algorithm SHA256` devolve `459CED6912DD35736FF8EA4A32DC22EB1A2A266342BC124FBFF95280FE4F97BA` (valores lidos pelo planeador em 2026-11-29).
6. O `MEGA_PROMPT.md` não foi alterado por nenhum agente.
