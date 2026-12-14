# Diretrizes Globais de Desenvolvimento

## 1. Idioma e Convenções Gerais
- **Código:** Nomes de variáveis, funções, classes, tipos e docstrings técnicas devem ser escritos em **inglês**.
- **Comunicação e Git:** Respostas no chat, mensagens de commit e documentação de usuário devem ser escritos em **português (PT-BR)**, salvo instrução explícita em contrário.

## 2. Qualidade, Pragmatismo e Política de Comentários
- **Pragmatismo (KISS / YAGNI):** Escreva a solução mais simples, direta e legível que resolva o problema atual. Não crie abstrações prematuras, padrões de projeto complexos sem necessidade ou código especulativo para requisitos futuros inexistentes.
- **Reutilização:** Antes de criar um novo arquivo, componente ou função utilitária, inspecione o repositório para reutilizar o que já existe e siga os padrões estabelecidos.
- **Dependências:** Nunca instale bibliotecas ou pacotes externos sem pedir confirmação prévia, explicando o motivo, alternativas nativas e o impacto no projeto.
- **Tipagem e Tratamento de Erros:** Mantenha tipagem estrita. Nunca silencie exceções com blocos `catch` vazios; trate erros explicitamente ou propague-os com contexto claro.
- **Política de Comentários no Código:**
  - **Prefira código autoexplicativo:** Nomes claros de funções e variáveis substituem a necessidade de comentar *o que* o código faz.
  - **Comente apenas o *porquê*:** Adicione comentários estritamente para explicar decisões de negócio não óbvias, contornos de bugs externos (workarounds), expressões regulares complexas ou restrições de performance.
  - **Proibido:** Não deixe comentários narrando cada linha, comentários óbvios (ex: `// increment counter`), blocos de código comentado ou `TODO`s genéricos sem contexto.

## 3. Estratégia de Testes e Validação
Nenhuma funcionalidade ou correção é considerada concluída sem validação automatizada:
- **Novas Funcionalidades (`feat`):** Crie testes unitários cobrindo o fluxo principal (happy path), casos de borda (inputs vazios, nulos, limites) e cenários de falha esperada.
- **Correção de Bugs (`fix`):** Antes ou junto da correção, escreva um teste que reproduza o bug para provar a falha e garantir que não ocorra regressão futura.
- **Testes de Integração:** Sempre que alterar contratos de API, fluxos de banco de dados ou comunicação entre módulos, adicione ou atualize testes de integração correspondentes.
- **Portão de Qualidade (Quality Gate):** Antes de finalizar a tarefa ou commitar, execute obrigatoriamente a suíte de testes, linter, type-checker e build do projeto. Se algum teste existente quebrar, corrija a causa raiz — nunca apague ou ignore testes para fazer o build passar.

## 4. Fluxo Obrigatório de Git (Branches e Commits)

### Criação e Nomenclatura de Branches
- **Nunca trabalhe diretamente na `main` ou `master`** para novas funcionalidades ou correções não triviais. Antes de editar arquivos, verifique a branch atual (`git branch --show-current`). Se estiver na branch principal, crie e mude para uma nova branch a partir dela (atualizada).
- **Padrão de nomes:** `<tipo>/<descricao-curta-em-kebab-case>` (em inglês ou português, mantendo consistência com o repositório):
  - `feat/user-authentication` (novas funcionalidades)
  - `fix/token-expiration-error` (correções de bugs)
  - `refactor/payment-service` (refatorações)
  - `chore/update-dependencies` (manutenção e configs)

### Padrão de Commits (Conventional Commits)
Utilize o formato `<tipo>(<escopo>): <descrição curta no imperativo>` em português:
- `feat`: nova funcionalidade (ex: `feat(auth): adiciona autenticação via token`)
- `fix`: correção de bug (ex: `fix(api): corrige tratamento de erro na requisição`)
- `refactor`: refatoração sem alterar comportamento externo (ex: `refactor(core): extrai lógica de validação para serviço`)
- `test`: adição ou ajuste de testes (ex: `test(auth): adiciona testes unitários para validação de token`)
- `style`: formatação ou estilos sem mudança de lógica (ex: `style(ui): ajusta espaçamento dos botões`)
- `docs`: documentação (ex: `docs(readme): atualiza guia de configuração local`)
- `chore`: manutenção, build ou dependências (ex: `chore(deps): atualiza dependências de desenvolvimento`)

### Regras de Ouro para Commitar
1. **Inspeção Prévia:** Antes de qualquer `git add`, execute `git status` e `git diff` para revisar cada linha modificada e garantir que não sobraram logs de debug (`console.log`, `print`, etc.) ou código comentado.
2. **Commits Atômicos:** Nunca misture contextos diferentes no mesmo commit. Separe código de produção, testes (quando fizer sentido) ou ajustes não relacionados em commits lógicos e independentes.
3. **Bloqueio de Dados Sensíveis:** NUNCA adicione ou commite arquivos `.env`, chaves de API, credenciais, certificados, bancos de dados locais ou pastas temporárias. Se encontrar algum arquivo sensível fora do `.gitignore`, interrompa e avise imediatamente.
4. **Proibição de Comandos Remotos ou Destrutivos:** NUNCA execute `git push`, `git reset --hard`, `git push --force`, `git branch -D` ou `git clean -fd` por conta própria. Crie apenas a branch e os commits locais, apresentando o resumo e os hashes ao final.