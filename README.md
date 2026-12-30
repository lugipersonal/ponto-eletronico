# 🕐 Ponto Eletrônico - Sistema Web

Uma aplicação **moderna e responsiva** para controle de entrada e saída que funciona em qualquer computador local com acesso WiFi. Sem dependências complexas - roda com Python 3!

## ✨ Características

- ✅ Interface moderna com design intuitivo
- 📱 Totalmente responsiva (celular, tablet, desktop)
- 🌐 Acesso via WiFi na rede local
- ⚡ Leve e rápido (sem dependências pesadas)
- 📊 Histórico completo de registros
- 👥 Gerenciamento de usuários
- 🔒 Autenticação integrada
- 💾 Banco de dados local (SQLite)
- 🐍 Roda com Python 3 (pré-instalado no Windows)

## 🚀 Iniciar em 3 Passos

### 1️⃣ Windows - Duplo clique no arquivo
```
iniciar.bat
```

### 2️⃣ Mac/Linux - Execute no terminal
```bash
chmod +x iniciar.sh
./iniciar.sh
```

### 3️⃣ Ou execute diretamente
```bash
python server.py
```

Você verá:
```
✅ Servidor rodando!
📱 Local: http://localhost:3000
🌐 WiFi: http://192.168.1.50:3000
```

## 🔁 Iniciar Automaticamente com o Windows

O `iniciar.bat` instala o servidor como tarefa agendada (`PontoEletronico`), que sobe a cada logon do Windows e reinicia o servidor se ele cair.

1. Instale o Python 3 no computador (marque "Add python.exe to PATH") e copie a pasta do projeto.
2. Duplo clique em `iniciar.bat` e escolha **[2] Instalar como serviço** (pede permissão de administrador; também libera a porta 3000 no firewall). Escolha quando iniciar:
   - **L – ao fazer logon** (padrão; use se a pasta estiver no Google Drive, que só monta após o logon);
   - **B – ao ligar o PC**, sem precisar logar (use com a pasta em disco local, ex.: `C:\PontoEletronico`).
3. Pronto: após reiniciar o Windows, o servidor inicia sozinho. Log em `logs\server.log`.

Comandos diretos: `iniciar.bat instalar [logon|boot]`, `remover`, `iniciar`, `parar`, `status`, `console`.

## 📱 Acessar a Aplicação

### No Computador (Local)
Abra seu navegador e acesse:
```
http://localhost:3000
```

### No Celular/Tablet via WiFi

1. **Encontre o IP do seu computador:**
   - **Windows**: Abra `cmd` e digite `ipconfig` → procure por `IPv4 Address`
   - **Mac**: Abra `Terminal` e digite `ifconfig` → procure por `inet`

2. **No celular/tablet**, acesse:
   ```
   http://<seu-ip>:3000
   ```
   
   **Exemplo**: Se seu IP é `192.168.1.50`, acesse `http://192.168.1.50:3000`

## 👤 Login Padrão

```
📧 Email:  admin@ponto.local
🔑 Senha:  123456
```

## 📋 Como Usar

### 1. Registrar Ponto

1. Faça login com suas credenciais
2. Use os botões:
   - **➜ Entrada** (verde) - Registrar entrada
   - **← Saída** (vermelho) - Registrar saída
3. O registro é salvo instantaneamente

### 2. Ver Registros de Hoje

Todos os registros do dia aparecem em **"Registros de Hoje"** com:
- Tipo (Entrada/Saída)
- Horário exato

### 3. Ver Resumo do Dia

A seção **"Resumo"** mostra:
- ⏱️ Primeira entrada
- 🛑 Última saída  
- ⏳ Total de horas trabalhadas

### 4. Consultar Histórico

Acesse a aba **📊 Histórico** para:
- Ver registros de períodos anteriores
- Filtrar por: 7, 30 ou 90 dias

### 5. Gerenciar Usuários

Acesse a aba **⚙️ Gerenciar** para:
- Listar todos os usuários
- Criar novos usuários (nome, email, senha, CPF, matrícula, departamento, administrador)
- Configurar o relatório: dados do empregador e horas a trabalhar por dia da semana

### Atestados e feriados

Na aba **🗓 Lançamentos** (só para administradores):

- **🩺 Atestados**: escolha o funcionário e o período (de/até) e lance. Os dias ficam abonados no
  relatório (*ATESTADO*, sem falta e sem horas a trabalhar). Para atestado de comparecimento/parcial,
  informe as **horas abonadas** (um único dia): elas são descontadas da jornada do dia.
  É possível filtrar e remover atestados lançados.
- **🎉 Feriados**: lance feriados em qualquer data, com a opção *Repetir todo ano*. Há atalho para os
  feriados móveis do ano selecionado (Carnaval, Sexta-feira Santa e Corpus Christi, calculados pela Páscoa).
  Os feriados nacionais fixos já vêm cadastrados. Feriados locais (ex.: 30/11 no DF) devem ser lançados
  por você.

### Relatório mensal

Cada dia tem 2 registros: **Entrada** e **Saída**. O almoço é **fixo e automático: 11:00:00 às 12:00:00**
(constantes `ALMOCO_INICIO` e `ALMOCO_FIM` no `server.py`); o relatório sempre mostra esses horários
nos dias com entrada.
Na aba **📄 Relatório** (só para administradores) escolha o funcionário e o mês e clique em
*Abrir relatório para impressão*; depois use *Imprimir / Salvar PDF*.

- Horas trabalhadas = (saída − entrada) − parte do almoço fixo que cair dentro do expediente
  (quem sai antes das 11:00 ou entra depois das 12:00 não tem desconto)
- Diferença para a jornada do dia: positiva → horas extras; negativa → horas não trabalhadas
- Fim de semana sem batidas → *Descanso remunerado*; feriado → *FERIADO*; atestado de dia inteiro → *ATESTADO*
- Dia útil passado sem batidas → *FALTA*; dia com batida faltando → *HORÁRIOS DIVERGENTES*
- Totais no rodapé, com saldo `( - )` ou `( + )`

Para corrigir um esquecimento use **Ajustar batida** (aba Relatório): informe data, tipo e hora
(hora vazia remove a batida).

## 🗄️ Banco de Dados

Os dados são armazenados em um arquivo SQLite (`data/ponto.db`).

**Tabelas:**
- `usuarios` - Dados dos usuários
- `registros` - Registros de entrada e saída (o almoço não é gravado: é fixo)
- `config` - Cabeçalho do relatório e jornada semanal
- `feriados` - Feriados (`MM-DD` = todo ano, `AAAA-MM-DD` = data específica)
- `atestados` - Atestados (período, horas abonadas e observação)

## 📁 Estrutura do Projeto

```
ponto-eletronico/
├── server.py                 # Servidor Python (único arquivo necessário)
├── iniciar.bat              # Script para iniciar no Windows
├── iniciar.sh               # Script para iniciar em Mac/Linux
├── public/
│   ├── index.html           # Interface HTML
│   ├── css/
│   │   └── styles.css       # Estilos CSS (design moderno)
│   └── js/
│       └── app.js           # Lógica JavaScript
├── data/
│   └── ponto.db             # Banco de dados (criado automaticamente)
└── README.md                # Este arquivo
```

## 🌐 Como Funciona em Rede

1. Certifique-se que todos os dispositivos estão na **mesma rede WiFi**
2. No outro dispositivo (celular/tablet), abra o navegador
3. Digite: `http://<IP-DO-COMPUTADOR>:3000`

**Exemplo:**
- Seu PC tem IP: `192.168.1.50`
- No celular, acesse: `http://192.168.1.50:3000`

## 🔍 Encontrar o IP do Seu Computador

### Windows
1. Abra `cmd` ou `PowerShell`
2. Digite: `ipconfig`
3. Procure por **"IPv4 Address"** (ex: `192.168.1.50`)

### Mac/Linux
1. Abra `Terminal`
2. Digite: `ifconfig`
3. Procure por **"inet"** (ex: `192.168.1.50`)

## 🛠️ API Endpoints

### Autenticação
- `POST /api/auth/login` - Fazer login
- `GET /api/auth/valida?usuarioId=<id>` - Validar sessão

### Registros
- `POST /api/registros/registrar` - Registrar `entrada` ou `saida`
- `POST /api/registros/manual` - Lançar/remover batida de um dia (ajuste)
- `GET /api/registros/dia?usuario_id=<id>` - Registros do dia
- `GET /api/registros/historico?usuario_id=<id>&dias=30` - Histórico
- `GET /api/relatorio?usuario_id=<id>&mes=AAAA-MM` - Dados do relatório mensal

### Configuração
- `GET /api/config` / `POST /api/config` - Cabeçalho e jornada semanal
- `GET /api/feriados?ano=AAAA` - Feriados do ano (os anuais já expandidos)
- `POST /api/feriados` - Lançar feriado (`data`, `descricao`, `anual`)
- `POST /api/feriados/remover` - Remover feriado (`chave`)
- `GET /api/atestados?usuario_id=<id>` - Listar atestados
- `POST /api/atestados` - Lançar atestado (`usuario_id`, `data_inicio`, `data_fim`, `horas_abonadas`, `descricao`)
- `POST /api/atestados/remover` - Remover atestado (`id`)

### Usuários
- `GET /api/usuarios/` - Listar todos
- `POST /api/usuarios/criar` - Criar novo usuário

## 🐛 Troubleshooting

### "Porta 3000 já está em uso"
```bash
# Mude a porta no arquivo server.py, linha:
# PORT = 3000  # Mude para 3001, 3002, etc.
```

### "Não consigo acessar via WiFi"
- ✅ Verifique se está na mesma rede WiFi
- ✅ Confirme que está usando o IP correto
- ✅ Teste primeiro com `http://localhost:3000`
- ✅ Verifique se o firewall não está bloqueando porta 3000

### "Erro de conexão"
- ✅ Certifique-se que o servidor está rodando
- ✅ Verifique se digitou o IP corretamente

## 🔒 Notas de Segurança

⚠️ **Esta é uma versão de desenvolvimento para uso local.** Para produção, implemente:
- Senhas com hash (bcrypt)
- JWT tokens
- HTTPS
- Validações mais robustas
- Logs de auditoria

## 📞 Requisitos

✅ **Python 3.6+** (pré-instalado na maioria dos computadores)
✅ **Navegador moderno** (Chrome, Firefox, Safari, Edge)
✅ **Conexão WiFi** (para acessar de outro dispositivo)

## 📄 Licença

MIT - Livre para usar e modificar.

---

**Desenvolvido com ❤️ para simplificar o controle de ponto eletrônico**
