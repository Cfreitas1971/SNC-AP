# Correções aos XSD de trabalho e tabelas fonte

Ficheiro gerado por `scripts/gerar_xsd_trabalho.py`. Não editar à mão. Não tem data nem hora, para duas
execuções darem bytes iguais. Os originais em `dados/` não se alteram.

## Correções P1 a P7

| # | Perfil | O que se corrige | Fonte |
|---|---|---|---|
| P1 | NT2017 | O espaço de nomes do XML Schema usa `https://`; o correto é `http://`. | MEGA_PROMPT 4.1; L5 2.1 e 3 (P1) |
| P2 | NT2017 | Os `xs:include` apontam para `TiposDadosS3CP` e `TiposDadosRubricas` sem o prefixo `NT2017n1_01_` (duas grafias de extensão); passam a apontar para os ficheiros que existem. | MEGA_PROMPT 4.1; E-004; L5 2.1 e 4.1 |
| P3 | NT2017 e NT2026 | `StringNaoVazia` usa lookahead negativo, que o libxml2 não suporta; passa a `[\s\S]*\S[\s\S]*`. | MEGA_PROMPT 4.1; L5 2.4 n.º 1 |
| P4 | NT2017 e NT2026 | Quatro padrões (`InteiroMaiorQueZero`, `StringNIF`, `Data`, `DataHora`) trazem `^` e `$`, que em XSD são carateres literais; retiram-se (o XSD ancora sempre). | MEGA_PROMPT 4.1; L5 2.4 n.º 1 |
| P5 | NT2026 | O tipo `StringAlfaNum9`, usado por BA, DODES e DOREC, não existe; define-se com o padrão `([A-Z0-9]{9})?` (hipótese, D-06, a confirmar na P-07). | MEGA_PROMPT 4.1 (hipótese); D-06; L5 2.4 n.º 2 |
| P6 | NT2026 | `DFC42` e `DFC43` têm o atributo `minOccurs` num `xs:enumeration`, que o esquema não admite; retira-se. | MEGA_PROMPT 4.1; L5 2.4 n.º 4; D-07 |
| P7 | NT2017 | Replica no esquema de 2017 os tipos de 2026: `Medida` e `FonteFinanciamento` de BA e DODES e `Programa`, `Medida` e `FonteFinanciamento` de DOREC passam a `StringAlfaNum3` (7 elementos); `totalDigits` 18 em `DecimalS3CP` e `DecimalS3CPPositivo`. | E-003; A-04; D-08 (assumida) |

## Perfil NT2017

### XSD (dados/NT2017)

| Original | SHA-256 do original | SHA-256 da cópia | Correções |
|---|---|---|---|
| `NT2017n1_01_AFT.XSD` | `b12c427a784e4014a4dfb47e24a2ec94fc832a3a569334d084e202bd8ab43c19` | `3dd22bd0bd705dd4303fef16861e0f0444f07ea74ec14751c5c1d42f7d800f38` | P1 ×2, P2 ×2 |
| `NT2017n1_01_AI.XSD` | `17b2709d0cba32a9c2947712ff17b4e476a30fb59684baae011fdbf4d9bdee9f` | `5ae0913f783d9b1eb8859c6e003efac6d16d52af78079917634efd897139321d` | P1 ×2, P2 ×2 |
| `NT2017n1_01_BA.xsd` | `da49eb3ae00af2899f76843a33b2cbf3fc5c9f52cd693791f8700ab8a8edb36f` | `b84fe1dafa38819c16891900ff12ddcffb9ca1b81df194d31a5486cf299240ea` | P1 ×2, P2 ×2, P7 ×2 |
| `NT2017n1_01_BLC.XSD` | `3096e6bb1f86f67e1a1b6b7fa220e66035ee999003cf9e81014e1368699f92ff` | `d1c5d9f41e2201d965f300a48298daa371679d85b8410288513da05da7e0187f` | P1 ×2, P2 ×2 |
| `NT2017n1_01_CPLC.xsd` | `61f75e0f862b8e8b899fcd26cc1ea23416d1af4b5cdb678a62b784a2eed94d9a` | `0195ff41894d1a53573f5736699444c2e22a66751a006d6aa00aeb1bcaecbb67` | P1 ×2, P2 ×2 |
| `NT2017n1_01_DAPL.XSD` | `3f8cf9ecf02eaa4157b8ff15b5da8a51da37b5193f2b2fa52f1791b476727bb1` | `4ac314788d0143c151e05b4600d87f0775d7f58a519989ff17301e69e34e20ed` | P1 ×2, P2 ×2 |
| `NT2017n1_01_DDORC.XSD` | `9bc4a00c46f531b1a19f78074a328e5b629a982bbf2aab6b0e198e4e258e9936` | `41ebf5423126f38b74c4e0b1f3d81b0b72bdea717b5f2b5c3e6363b047d4bc85` | P1 ×2, P2 ×2 |
| `NT2017n1_01_DFC.XSD` | `7358a6faf56d1c20e1d62319426d594476a9bcddde93f3713db872b29a896971` | `a78ef74a6942ce4edbb7e1c8794d02dbb9af990fbd8f291d4bf4a1ba0b226ab9` | P1 ×2, P2 ×2 |
| `NT2017n1_01_DODES.XSD` | `a322c0ab35c5b0e18f06e7d1ef6f6b93971119c23ceb9e3b512c4f09e87cc0d7` | `a6416806670cf6465753fe3a4ff099c46979f0c2b241d0a1b4db192f4965f6c7` | P1 ×2, P2 ×2, P7 ×2 |
| `NT2017n1_01_DOREC.XSD` | `2cbd012ad7cf500512dd2d1ce7c9510fc06e28f632cc06e1b8463dedf140825b` | `f4ec43262f3d6db57525970472aa7e8b7b84de8a9cea2df96ed127f4c4acc722` | P1 ×2, P2 ×2, P7 ×3 |
| `NT2017n1_01_DPPI.XSD` | `336f2cde6cde78bdbc3c5755a37010be7b8b8fe487aa80c2c0119d8267e71b59` | `6a2bcd1851e9fd6a44732a8d3a16dd6245a1e7d8e282eb0e516b7aee1e302da5` | P1 ×2, P2 ×2 |
| `NT2017n1_01_DR.XSD` | `a37ecdbee984b894c5c17d20be3ecd427f06cca1f3351188186bb0628360e2a6` | `e904d6cd997f4dd047229037b6f4ea2f183cf4ccb4445e9a095ff52e267f950c` | P1 ×2, P2 ×2 |
| `NT2017n1_01_DTAS.xsd` | `e477755b2594c503560960e9c1f2b27b056c55d8cd0b23878c5cc2e1a17ea65b` | `85801bb9ae581021b1cb5f92dbd8a4a36be475067ce78d5a8d19cb3ae821ea28` | P1 ×2, P2 ×2 |
| `NT2017n1_01_EC.XSD` | `52e90c4257a3710388d0f48baa7853c8458b51768b60278cf21e702b5e41b441` | `4e4d90314995520f96c6ed3ce10253000cb3c5a2dd1097bc29b5b65f9af281fd` | P1 ×2, P2 ×2 |
| `NT2017n1_01_PI.XSD` | `a8a6785eb5f398e9fb4a0fcd6d179908a89a36166e6db162d010573dc75774c2` | `3ceaba963f4da32b252cc6f9e22012d50e699dac988b3924cb4cfe06f88333f9` | P1 ×2, P2 ×2 |
| `NT2017n1_01_TiposDadosS3CP.xsd` | `a731bd071613035d9e1bf6e98429d3e200eefb9df965ecd7fa62e965d815e284` | `a4ccfc7e1cb9c96f8eb8f48b397b34429aa2ef27897c2cad748ef9d1b0a229bf` | P1 ×2, P3 ×1, P4 ×4, P7 ×2 |
| `NT2017n1_01_TiposDadosRubricas.xsd` | `6c863c67ddbe1d81ce9703844f53db1e0a80ee5732a159df84c8a1748879a3f5` | `85642dee5720ce10189f4a887c815bc6297b7820f432b11fbd30c0b12202b9be` | P1 ×2 |

### Tabelas fonte (dados/NT2017), copiadas byte a byte

| Ficheiro | SHA-256 |
|---|---|
| `NT2017n1_RubricasAFT.xml` | `53e3f5070448a611ef11e42331ada8f457ec59250aa0990627a603fa2ccc3e2c` |
| `NT2017n1_RubricasAI.xml` | `75e0a795c83f9b90884e3ee1c143644988bf7a94a6914b6212f39d31104f5db0` |
| `NT2017n1_RubricasBA.xml` | `63bc3422831b630cbbb8c8de94557ac4e3ce82ed4465dbaef81d6dd69ffbba86` |
| `NT2017n1_RubricasDTAS.xml` | `1a45aaee21a9711bda525ff22f3a072a382dce53e18122ce30c94108a8ddf826` |
| `NT2017n1_RubricasPI.xml` | `9ab9f0d6daa80eeea549a424981d1937ff15f853449e7347af116d97b4888b0a` |
| `NT2017n1_RubricasBLC_2019.xml` | `7377877df90443d5dbaa6e16468363444fb61c9463382bc7e9a8b941fc936b04` |
| `NT2017n1_RubricasDAPL_2019.xml` | `96c6fe9ca4b78db335b6ca5a1f86ba9f2fa29d33502986de54f87a4b60f2d0fe` |
| `NT2017n1_RubricasDDORC_2019.xml` | `491fb557cccf4b01d4a4f6791bff1bcc700a661a47f1366023c88ef94f55e992` |
| `NT2017n1_RubricasDFC_2019.xml` | `e9b699e7fce50ab48551320299740997aa609f1432f621a2a70ac7ca06bda42b` |
| `NT2017n1_RubricasDPPI_2019.xml` | `9cc593a4bfc43772fb375f9c95a6af98e158b1590da68443c4fd32499a1f3157` |
| `NT2017n1_RubricasEC_2019.xml` | `ba90a5d34c2f89458cfed7e83102c403641e0b8a23554ab5352c2229f78cc727` |
| `NT2017n1_RubricasDR_Desde2022.xml` | `b5eccb7176364a2abaea295385b9e27b9b149137104b6eef22d111dd31316618` |
| `NT2017n1_RubricasContasBLC_Desde2022.xml` | `0c1270ada36d4cefca894657d58121e8cfadf3d0f35107bfddd8647c6d842a7c` |
| `NT2017n1_RubricasContasDR_2019.xml` | `6f77331f6a9096b21fc64a7275daf5ca7342c4cec98a8c48279852adf33ea8cb` |
| `NT2017n1_PlanoContasCentral_Desde2022.xml` | `64d15a4f19dfcc3196f3e08fa9f798b2dc5e935293c79376196ed751ef88bbcf` |
| `NT2017n1_Periodo.xml` | `0de66ab6a3a82c5c819c48ccb363f433bb14cb487c99578d605aa1289bdd9ff0` |
| `NT2017n1_Periodicidade.xml` | `454ae917e64cfd09694d554b27b9ba9da576dc72d8faf8e20bceecb7bf6aae2c` |
| `NT2017n1_TiposFicheiros.xml` | `fe0449cb1f355d1651b016e4c87549fcbc0cf2a77df9003740196440ce9d0a77` |
| `NT2017n1_PlanosContas.xml` | `442c0f226e95a4746ece32e3119684f9ffddd406925abb5bd73b45c330c982fc` |
| `NT2017n1_TipoReceitaDespesa.xml` | `8b8b702adff573236b50b3acb5ad973d871d49cd3b5c2747b24f00613a1680da` |
| `NT2017n1_TiposContasCPLC.xml` | `b679e0c3043c750d1f547a8ba909a768f7ba58e25aaf70399e3fc6cf74039e90` |
| `NT2017n1_GruposFontesFinanciamento.xml` | `f3c7be48d46b287f754429f73df98df253c3bcc664a9bfd5ff2ce3cd2585b200` |

## Perfil NT2026

### XSD (dados/NT2026)

| Original | SHA-256 do original | SHA-256 da cópia | Correções |
|---|---|---|---|
| `NT2026n1_01_AFT.XSD` | `2eeb6e0bc699d738db957aba3c025663ea682606c2ef099a7d64a2312a0ffe92` | `6f769bc42933102c7e0aa62e9d0318701952e521c13a27fe532043dc614e64ef` | nenhuma |
| `NT2026n1_01_AI.XSD` | `28b421263ef6d47a0668d3f45b3515c4d76e1a8f522f7c9d87d2eae8ebdcc893` | `7db0a3ad7b414f81fdc41021b647a87aa2afdecd247543df4ae0d2b24320ab08` | nenhuma |
| `NT2026n1_01_BA.XSD` | `674d1f2a9b06bc43242d4f472014c207da82d7e7a5eeeeb6fde0f92a944b4a67` | `15ea6ec32a253502ac59266729212e3eca55f643ba32f76805bf841cc769b931` | nenhuma |
| `NT2026n1_01_BLC.XSD` | `8789eac4a065d868339509dd70f2396f818d207db66c0afb61ac05c94ca7a649` | `4056fe5269806256533dff9fa665053386fd2d5c2e842ad2407e60d86bc6f786` | nenhuma |
| `NT2026n1_01_CPLC.XSD` | `c0e1e72fb1e7e2cfb850f60e454838caf51dfb9dc91521049bf2df5347cb7ffc` | `1a1636eeabca120ad0598c2fa663ae5bf3263cf7cb1aae196822c25463a5160c` | nenhuma |
| `NT2026n1_01_DAPL.XSD` | `eea66d97e114623aab1c8e42e28ecf260b82bcdd33ad60180b72c899a5831f1b` | `37af21f1510d7a8d802d324174538b5caf1afaa483ae94445a6fda386118c9f8` | nenhuma |
| `NT2026n1_01_DDORC.XSD` | `16d31c8fbfa4e37092df758c88b9b1ded4fe3abedf2439d6aba65ec9bb7e53a7` | `c080935cfd8393b3e7de862531b631c7a2bb974f3f7e9ac566ebbd6c9192ca3c` | nenhuma |
| `NT2026n1_01_DFC.XSD` | `dbf20df7613e851c56196af68909352fe3a5bf219093e98251bcc9f5a9ff3a59` | `ba0588ecb358776cb935ff879d081e0e97bd1667da4bea14764ae98cf90c978e` | nenhuma |
| `NT2026n1_01_DODES.XSD` | `65271f354326f2074207934110dfbc70712fce7c7498e68b5252d235f6ba94e2` | `feb884b4dc5ff425d7607abc91fa430bc186a5ca1225bdd98cde7dccedea0e18` | nenhuma |
| `NT2026n1_01_DOREC.XSD` | `2e06312b41d9826a7a79ee277e053a579c91f1c70d0f242078fd0142e2741921` | `89c9feb9454a738cb5b3c317275842c7088238034594564fd9bf4973fbfa713e` | nenhuma |
| `NT2026n1_01_DPPI.XSD` | `510ed30d39fef2c36770ce73826aa3b197b5acc85761cad9a9e2330ef3e9540c` | `80ba6f27cdca2a02308773b05e4befad208a6e40d7ef5e9f26fb8027491e656c` | nenhuma |
| `NT2026n1_01_DR.XSD` | `19e1847f99949c473bbc1283efff60a35e8431cba55a4861448497925912825a` | `dfa3fd1b9a3df3b723511178c537e348ba6bdf3d8be0f37dd671dfd253b0ecf5` | nenhuma |
| `NT2026n1_01_DTAS.XSD` | `4922cb39f02f51ad5c8d91c975812e8f9fcd0a04e5cfb1400eae3c8505f6c2c0` | `9973af124e9cf7456a0090d61d65b593966afc1aadaca4bad5c723b2085f564a` | nenhuma |
| `NT2026n1_01_EC.XSD` | `327c7bf67e9808047e714da2c2809ffe7902ef2fa915357cffe1d887ef0c85e5` | `c35000a3375e9bd890c3edc8d6462940ce3f11827f688182ebac62529131d14b` | nenhuma |
| `NT2026n1_01_PI.XSD` | `934ec5f038194769b1604ace22f8552c4ecc1814e3e3f541d549612ec16c3b2b` | `3c1b9e28ae73e59aba9351f108858019d97098b568d26ed89b1cdb969ea22d74` | nenhuma |
| `NT2026n1_01_TiposDadosS3CP.XSD` | `095dcc9ef97cbf1b934579ac3214b766ea0b7b3d20f8c960e5dac90f8fdc2284` | `a99dda8981ffb07193e628fd85f63e6252fca9a74b719496e11ec989fbf12322` | P3 ×1, P4 ×4, P5 ×1 |
| `NT2026n1_01_TiposDadosRubricas.XSD` | `35d9908defcaaa43f77464ff8908851cbd8282dbf332d10e51dd3653a3e5d08a` | `13c5fbe8c86f69c46a6afb33bd31ceeedd477bfe227e0cbb51b5d875b598c25f` | P6 ×2 |

### Tabelas fonte (dados/NT2026), copiadas byte a byte

| Ficheiro | SHA-256 |
|---|---|
| `NT2026n1_GruposFontesFinanciamento_Desde2018.xml` | `f3c7be48d46b287f754429f73df98df253c3bcc664a9bfd5ff2ce3cd2585b200` |
| `NT2026n1_Periodicidade_Desde2018.xml` | `454ae917e64cfd09694d554b27b9ba9da576dc72d8faf8e20bceecb7bf6aae2c` |
| `NT2026n1_Periodo_Desde2018.xml` | `0de66ab6a3a82c5c819c48ccb363f433bb14cb487c99578d605aa1289bdd9ff0` |
| `NT2026n1_PlanoContasCentral_Desde2022.xml` | `64d15a4f19dfcc3196f3e08fa9f798b2dc5e935293c79376196ed751ef88bbcf` |
| `NT2026n1_PlanosContas_Desde2018.xml` | `442c0f226e95a4746ece32e3119684f9ffddd406925abb5bd73b45c330c982fc` |
| `NT2026n1_RubricasAFT_Desde2018.xml` | `53e3f5070448a611ef11e42331ada8f457ec59250aa0990627a603fa2ccc3e2c` |
| `NT2026n1_RubricasAI_Desde2018.xml` | `75e0a795c83f9b90884e3ee1c143644988bf7a94a6914b6212f39d31104f5db0` |
| `NT2026n1_RubricasBA_Desde2018.xml` | `63bc3422831b630cbbb8c8de94557ac4e3ce82ed4465dbaef81d6dd69ffbba86` |
| `NT2026n1_RubricasBLC_Desde2019.xml` | `7377877df90443d5dbaa6e16468363444fb61c9463382bc7e9a8b941fc936b04` |
| `NT2026n1_RubricasContasBLC_Desde2022.xml` | `0c1270ada36d4cefca894657d58121e8cfadf3d0f35107bfddd8647c6d842a7c` |
| `NT2026n1_RubricasContasDR_Desde2019.xml` | `6f77331f6a9096b21fc64a7275daf5ca7342c4cec98a8c48279852adf33ea8cb` |
| `NT2026n1_RubricasDAPL_Desde2019.xml` | `96c6fe9ca4b78db335b6ca5a1f86ba9f2fa29d33502986de54f87a4b60f2d0fe` |
| `NT2026n1_RubricasDDORC_Desde 2019.xml` | `1be5024c83edbb9293b7b4a54e4cb20a118efaa79398e814b68fc7a02751aac9` |
| `NT2026n1_RubricasDFC_aPartirDe2027.xml` | `78089f21317bf46a1b66288019d55f95fa41c6ca49eb6c106fec6494a2bac1ef` |
| `NT2026n1_RubricasDPPI_Desde2019.xml` | `9cc593a4bfc43772fb375f9c95a6af98e158b1590da68443c4fd32499a1f3157` |
| `NT2026n1_RubricasDR_Desde2022.xml` | `b5eccb7176364a2abaea295385b9e27b9b149137104b6eef22d111dd31316618` |
| `NT2026n1_RubricasDTAS_Desde2018.xml` | `1a45aaee21a9711bda525ff22f3a072a382dce53e18122ce30c94108a8ddf826` |
| `NT2026n1_RubricasEC_Desde2019.xml` | `ba90a5d34c2f89458cfed7e83102c403641e0b8a23554ab5352c2229f78cc727` |
| `NT2026n1_RubricasPI_Desde2018.xml` | `9ab9f0d6daa80eeea549a424981d1937ff15f853449e7347af116d97b4888b0a` |
| `NT2026n1_TipoReceitaDespesa_Desde2018.xml` | `8b8b702adff573236b50b3acb5ad973d871d49cd3b5c2747b24f00613a1680da` |
| `NT2026n1_TiposContasCPLC_Desde2018.xml` | `b679e0c3043c750d1f547a8ba909a768f7ba58e25aaf70399e3fc6cf74039e90` |
| `NT2026n1_TiposFicheiros_Desde2018.xml` | `fe0449cb1f355d1651b016e4c87549fcbc0cf2a77df9003740196440ce9d0a77` |
