# 📋 HUB de Gestão de Contratos (SAMC / SAP)

## 1. Visão Geral e Objetivo
O **HUB de Gestão de Contratos** é uma plataforma centralizadora desenvolvida para auxiliar o **Fiscal de Contrato** no acompanhamento diário e mensal de suas carteiras. O objetivo principal é tirar o controle de planilhas dispersas e anotações manuais, oferecendo uma visão clara de pendências documentais, status de colaboradores e do fluxo de medição/pagamento.

---

## 2. Interface e Experiência do Usuário (Baseado no Wireframe)

### 🖥️ Tela Inicial (Dashboard)
* **Menu Lateral (Sidebar - "Seus Contratos"):** Lista rápida com todos os contratos ativos vinculados ao fiscal para acesso direto aos detalhes de cada um.
* **Painel Central ("Estado dos Contratos"):** Grid de cartões (*cards*) representando cada contrato. Cada cartão exibe informações resumidas e uma **indicador visual de status (Semáforo)**:
  * 🟢 **Verde (Em dia / Completo):** Todas as obrigações do mês e cadastros estão regulares.
  * 🟡 **Amarelo (Pendente / Atenção):** Há alguma etapa em andamento (ex: aguardando aprovação do gerente, nota fiscal em análise ou formulário pendente).
  * 🔴 **Vermelho (Crítico / Atrasado):** *Sugestão para o 3º estado* — Indica pendências graves que bloqueiam o pagamento ou vencimento próximo de prazos.
* **Botão de Ação Rápida (`+`):** Localizado no canto inferior direito, permite adicionar um novo contrato a qualquer momento.

### 📝 Modal de Cadastro ("Novo Contrato")
Ao clicar no botão `+`, abre-se uma janela sobreposta (formulário) para registrar um novo contrato no HUB com os dados essenciais.

---

## 3. Funcionalidades e Dados Controlados

Cada contrato dentro do sistema funcionará como uma "pasta inteligente" dividida em **3 pilares**:

### Pilar A: Dados Cadastrais e Estrutura
Informações fixas ou de consulta rápida do contrato:
* **Identificação:** Número do contrato / Referência **SAP**.
* **Objeto:** Resumo do serviço prestado.
* **Financeiro:** Valor global e a moeda do contrato.
* **Responsáveis Internos:** Nome do Gerente do Contrato, Fiscal Administrativo e Fiscal Técnico.
* **Responsáveis da Contratada:** Identificação e contato dos **Prepostos**.
* **Requisito de SMS:** Indicador (Sim/Não) se o contrato exige acompanhamento de *Segurança, Meio Ambiente e Saúde*.

### Pilar B: Controle de Efetivo e Conformidade (Checklist Contínuo)
* **Gestão de Colaboradores:** Quantidade prevista vs. quantidade alocada.
* **Validação de Cadastro:** Status da documentação dos colaboradores (integração, ASO, crachás, etc.).
* **Protocolo de Notas Fiscais:** Verificação de existência de pendências fiscais ou bloqueios no protocolo.
* **Avaliação de Desempenho:** Controle para saber se o formulário de desempenho do contrato foi devidamente preenchido no período.

### Pilar C: Fluxo Mensal de Medição e Pagamento (Esteira de Processo)
Como todo mês ocorre a medição para pagamento do fornecedor, o sistema funcionará como um **rastreador de etapas** (tipo um *tracker* de entrega) para garantir que nenhum passo seja pulado:

```text
[1. Cálculo & RO] ➔ [2. Relatório] ➔ [3. Aprovação] ➔ [4. Medição & SAP] ➔ [5. FRS] ➔ [6. RM] ➔ [7. ANL (Pago)]
```

1. **Abertura de RO (Registro de Ocorrência):** Cálculo do que foi executado e registro dos serviços realizados no mês.
2. **Relatório Consolidado:** Geração do documento compilando os serviços do RO.
3. **Aprovação Gerencial:** Envio e validação do relatório para o Gerente do contrato.
4. **Medição e Pedido no SAP:** Lançamento oficial da medição e geração do pedido de compra/serviço no sistema SAP.
5. **Criação da FRS:** Emissão da *Folha de Registro de Serviço*.
6. **Criação do RM:** Geração do *Registro de Medição* (ou requisição vinculada ao fluxo).
7. **Emissão do NL:** Necessidade de Liberação (*Autorização/Aviso de Liquidação*) para efetivar o pagamento ao fornecedor.

---

## 4. Como o Sistema Funciona na Prática (Jornada do Usuário)

1. **Setup Inicial:** O fiscal cadastra seus contratos pelo botão `+`, preenchendo os dados básicos (SAP, valor, gerente, preposto e se possui SMS).
2. **Acompanhamento Diário:** Ao abrir o sistema, o fiscal bate o olho nos cards da tela inicial. Se um card está **Amarelo**, ele clica nele para ver o que falta (ex: *"Falta validar o cadastro de 2 colaboradores"* ou *"Aguardando aprovação do gerente no relatório consolidado"*).
3. **Fechamento do Mês:** O fiscal entra na aba de **Medição Mensal** do contrato e vai marcando os *checkboxes* conforme avança nas etapas (RO ➔ Relatório ➔ SAP ➔ FRS ➔ RM ➔ ANL).
4. **Conclusão:** Quando a etapa **NL** é concluída e não há pendências de NF ou formulário de desempenho, o card do contrato na tela inicial fica **Verde** até o início do próximo ciclo mensal.