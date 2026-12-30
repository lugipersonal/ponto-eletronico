# 🎯 INSTRUÇÕES DE USO - PONTO ELETRÔNICO

## Cenário 1: Usuário Comum - Registrar Ponto

### No seu computador/celular conectado à WiFi:

1. **Acesse a aplicação**
   - Local: `http://localhost:3000` (seu computador)
   - Remoto: `http://<seu-ip>:3000` (outro dispositivo)

2. **Faça login**
   - Email: `admin@ponto.local` ou seu email cadastrado
   - Senha: sua senha

3. **Registre sua entrada**
   - Clique no botão **➜ Entrada** (verde)
   - O registro é salvo instantaneamente

4. **Registre sua saída**
   - Clique no botão **← Saída** (vermelho)
   - O horário é registrado automaticamente

5. **Visualize seu resumo**
   - Veja "Primeira Entrada" e "Última Saída"
   - Total de horas trabalhadas aparece automaticamente

---

## Cenário 2: Consultar Histórico

1. **Abra a aba "Histórico"** (📊)
2. **Escolha o período:**
   - Últimos 7 dias
   - Últimos 30 dias
   - Últimos 90 dias
3. **Visualize seus registros** organizados por data

---

## Cenário 3: Administrador - Gerenciar Usuários

### Criar novo usuário:

1. **Abra a aba "Gerenciar"** (⚙️)
2. **Clique em "+ Novo Usuário"**
3. **Preencha os dados:**
   - Nome completo
   - Email (único)
   - Senha
   - Matrícula (opcional)
   - Departamento (opcional)
4. **Clique em "Criar Usuário"**

### Ver todos os usuários:

1. **Abra a aba "Gerenciar"** (⚙️)
2. **Veja lista completa** de usuários cadastrados
3. Cada usuário mostra:
   - Nome
   - Email
   - Matrícula
   - Departamento
   - Status (Ativo/Inativo)

---

## ⌨️ Atalhos Úteis

| Ação | Como Fazer |
|------|-----------|
| **Ir para Hoje** | Clique na aba "Hoje" (📅) |
| **Ver Histórico** | Clique na aba "Histórico" (📊) |
| **Gerenciar Usuários** | Clique na aba "Gerenciar" (⚙️) |
| **Fazer Login** | Digite email e senha |
| **Fazer Logout** | Clique em "Sair" no canto superior direito |
| **Registrar Entrada** | Clique no botão verde (➜) |
| **Registrar Saída** | Clique no botão vermelho (←) |

---

## 📊 Entendendo o Resumo do Dia

**Primeira Entrada**
- Mostra o horário do primeiro registro de entrada

**Última Saída**
- Mostra o horário do último registro de saída

**Horas Trabalhadas**
- Calcula automaticamente o tempo entre entrada/saída
- Se houver múltiplas entradas/saídas, soma tudo
- Exemplo: 1º entrada (08:00) → saída (12:00) = 4h
         2º entrada (13:00) → saída (17:30) = 4.5h
         Total = 8h 30m

---

## 🔐 Gerenciamento de Senhas

**Trocar sua senha:**
- Entre em contato com o administrador
- Ou use as credenciais fornecidas

**Redefinir senha de um usuário:**
- Administrador pode criar novo usuário com mesmo email

---

## 📱 Acessar pelo Celular

1. **Encontre o IP do computador:**
   ```bash
   # Windows: Abra cmd
   ipconfig
   # Procure: "IPv4 Address"
   ```

2. **Certifique-se que está na MESMA rede WiFi**

3. **Abra no navegador do celular:**
   ```
   http://<seu-ip>:3000
   ```

4. **Faça login e registre normalmente**

---

## 🎨 Interface Responsiva

A aplicação funciona perfeitamente em:
- 📱 Celulares (pequenos)
- 📱 Tablets (médios)
- 💻 Computadores (grandes)
- 🖥️ Monitores (muito grandes)

A interface se adapta automaticamente ao tamanho da tela!

---

## ⚠️ Dados e Privacidade

✓ Todos os dados são armazenados **localmente**
✓ Nenhuma informação é enviada para a nuvem
✓ O banco de dados está em: `data/ponto.db`
✓ Faça backups regularmente

---

## 🆘 Precisa de Ajuda?

### Problema: Não consigo fazer login
- ✓ Verifique se o email está correto
- ✓ Verifique se a senha está correta
- ✓ Peça ao administrador para redefinir

### Problema: O servidor não inicia
- ✓ Certifique-se que Python 3 está instalado
- ✓ Verifique se a porta 3000 não está em uso
- ✓ Tente novamente

### Problema: Não vejo meus registros
- ✓ Verifique se fez login
- ✓ Verifique se o registro foi criado (deve aparecer instantaneamente)
- ✓ Atualize a página (F5)

### Problema: Não consigo acessar via WiFi
- ✓ Verifique o IP correto
- ✓ Certifique-se de estar na mesma rede
- ✓ Teste primeiro com `localhost:3000`

---

## 💡 Dicas Práticas

1. **Mantenha a aplicação aberta** durante seu expediente
2. **Registre na entrada e saída** para ter cálculo correto
3. **Use a aba "Hoje"** para verificar seus registros
4. **Consulte "Histórico"** para verificar registros passados
5. **Avise o admin** se houver erro de registro

---

## 📈 Relatórios e Estatísticas

A aplicação mostra automaticamente:
- Registros do dia agrupados
- Total de horas trabalhadas
- Histórico completo
- Usuários ativos

Para análises mais detalhadas, consulte o administrador.

---

**Desenvolvido com ❤️ para simplificar seu dia a dia**
