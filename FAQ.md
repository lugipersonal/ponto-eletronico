# ❓ Perguntas Frequentes - Ponto Eletrônico

## 🚀 Iniciando

### P: Como faço para iniciar o servidor?
**R:** 
- **Windows**: Duplo-clique em `iniciar.bat`
- **Mac/Linux**: Abra Terminal e execute `./iniciar.sh`
- **Ou direto**: `python server.py`

### P: Qual é a porta padrão?
**R:** Porta `3000`. Acesse em `http://localhost:3000`

### P: Preciso instalar algo além do Python?
**R:** Não! Python 3 é a única dependência. Nenhuma biblioteca externa é necessária.

### P: Python não está instalado. Como faço?
**R:** 
1. Baixe em: https://www.python.org/downloads/
2. Execute o instalador
3. **IMPORTANTE**: Marque "Add Python to PATH"
4. Reinicie o computador

---

## 📱 Acessando

### P: Como acesso pelo celular?
**R:** 
1. Encontre o IP do seu PC (veja GUIA_INICIO.txt)
2. Na mesma rede WiFi
3. Abra: `http://<seu-ip>:3000`

### P: Por que não consigo acessar via WiFi?
**R:** Verifique:
- Está na mesma rede WiFi?
- IP está correto?
- Firewall do PC não está bloqueando porta 3000?
- Servidor está rodando?

### P: Pode conectar múltiplos dispositivos simultaneamente?
**R:** Sim! Vários celulares, tablets e PCs podem acessar ao mesmo tempo.

### P: O servidor precisa de internet?
**R:** Não! Funciona 100% offline, sem dependência de internet.

---

## 🔐 Login e Autenticação

### P: Qual é a senha padrão?
**R:** 
- Email: `admin@ponto.local`
- Senha: `123456`

### P: Como mudo minha senha?
**R:** Peça ao administrador para redefinir sua conta.

### P: Esqueci minha senha. O que faço?
**R:** 
1. Peça ao administrador
2. Ou abra arquivo `data/ponto.db` (requer ferramenta SQLite)

### P: Posso ter múltiplos usuários?
**R:** Sim! O administrador pode criar quantos usuários precisar.

### P: Como faço logout?
**R:** Clique em "Sair" (canto superior direito da página).

---

## ⏱️ Registros e Ponto

### P: Como registro minha entrada?
**R:** Clique no botão **➜ Entrada** (verde).

### P: Como registro minha saída?
**R:** Clique no botão **← Saída** (vermelho).

### P: O que fazer se registrei errado?
**R:** 
- Contacte o administrador
- Ele pode editar o banco de dados diretamente

### P: Como são calculadas as horas trabalhadas?
**R:** 
- Soma o tempo entre cada entrada/saída
- Exemplo: 08:00 → 12:00 (4h) + 13:00 → 17:00 (4h) = 8h total

### P: Preciso usar a aplicação todos os dias?
**R:** Sim, para registrar sua entrada e saída diariamente.

### P: Posso consultar registros de dias anteriores?
**R:** Sim! Vá para a aba **Histórico** (📊).

---

## 🗄️ Dados e Banco de Dados

### P: Onde os dados são armazenados?
**R:** No arquivo `data/ponto.db` (banco SQLite local).

### P: Posso fazer backup dos dados?
**R:** Sim! Copie o arquivo `data/ponto.db` para um local seguro.

### P: Quanto espaço os dados ocupam?
**R:** Muito pouco! Milhares de registros ocupam apenas alguns MB.

### P: Os dados podem ser perdidos?
**R:** Faça backups regulares do arquivo `ponto.db` para segurança.

### P: Posso exportar os dados?
**R:** 
- Precisa de ferramenta SQLite
- Ou peça ao administrador para extrair

---

## ⚙️ Problemas Técnicos

### P: Porta 3000 já está em uso
**R:** 
1. Abra arquivo `server.py`
2. Mude: `PORT = 3000` para `PORT = 3001`
3. Salve e reinicie

### P: "Connection refused" ao acessar
**R:** 
- Servidor não está rodando
- Verifique se inicializou corretamente
- Veja se apareceu a mensagem "[INICIADO]"

### P: Página não carrega
**R:** 
- Atualizar página (F5)
- Limpar cache do navegador
- Reiniciar servidor

### P: Erros no console do navegador
**R:** 
- Abra F12 para ver erro
- Contacte o administrador
- Pode ser um problema de servidor

### P: Aplicação muito lenta
**R:** 
- Feche outras abas do navegador
- Reinicie o servidor
- Verifique conexão WiFi

---

## 👥 Administração

### P: Como criar um novo usuário?
**R:** 
1. Abra aba **Gerenciar** (⚙️)
2. Clique em **+ Novo Usuário**
3. Preencha os dados
4. Clique em **Criar Usuário**

### P: Como editar um usuário?
**R:** Precisa ser feito diretamente no banco `data/ponto.db` (requer ferramenta SQLite).

### P: Posso deletar um usuário?
**R:** Precisa ser feito diretamente no banco de dados.

### P: Como saber quem registrou um ponto?
**R:** A aplicação mostra "Registros de Hoje" com nome de quem registrou.

### P: Quanto tempo leva para sincronizar entre dispositivos?
**R:** Instantaneamente! Todos veem os dados em tempo real.

---

## 🌐 Rede e WiFi

### P: Por que precisa estar na mesma rede WiFi?
**R:** A aplicação é local (não usa internet). Funciona apenas na rede local.

### P: Posso acessar de fora da rede WiFi?
**R:** Não, sem conexão VPN ou configuração extra.

### P: Como saber o IP do meu computador?
**R:** Veja em GUIA_INICIO.txt ou execute `ipconfig` (Windows) / `ifconfig` (Mac/Linux).

### P: Por que não conseguo acessar com 127.0.0.1?
**R:** Esse endereço só funciona no próprio computador. Use o IP da rede para outro dispositivo.

---

## 📱 Mobile/Responsividade

### P: A aplicação funciona bem no celular?
**R:** Sim! Interface 100% responsiva e otimizada para mobile.

### P: Preciso de aplicativo no celular?
**R:** Não! Funciona direto no navegador (Chrome, Safari, Firefox, etc).

### P: Consigo acessar com tela de bloqueio do PC ativa?
**R:** Sim! Desde que deixou o servidor rodando.

### P: Funciona offline no celular?
**R:** Não, precisa de conexão WiFi com o servidor.

---

## 🔄 Atualização e Manutenção

### P: Como atualizar a aplicação?
**R:** Baixe a versão mais recente e substitua os arquivos.

### P: Devo fazer backup antes de atualizar?
**R:** Sim! Sempre faça backup do arquivo `data/ponto.db`.

### P: A aplicação recebe atualizações?
**R:** Consulte a documentação do projeto para novidades.

---

## 🆘 Suporte e Ajuda

### P: Encontrei um bug. O que faço?
**R:** 
1. Anote os detalhes do problema
2. Contacte o administrador/desenvolvedor
3. Inclua a mensagem de erro (se houver)

### P: Quem devo contactar para problemas?
**R:** Contacte o administrador da aplicação na sua organização.

### P: A aplicação é gratuita?
**R:** Sim! Licença MIT - totalmente livre.

### P: Posso modificar o código?
**R:** Sim! É open source. Faça as modificações que precisar.

---

## 📋 Resumo de Acesso Rápido

| Item | Resposta |
|------|----------|
| **Iniciar** | `iniciar.bat` (Windows) ou `./iniciar.sh` (Mac/Linux) |
| **URL Local** | `http://localhost:3000` |
| **URL Remota** | `http://<seu-ip>:3000` |
| **Login Padrão** | `admin@ponto.local` / `123456` |
| **Dados** | Arquivo `data/ponto.db` |
| **Suporte** | Veja GUIA_INICIO.txt ou INSTRUCOES_DE_USO.md |

---

**Não encontrou a resposta? Contacte o administrador do sistema!**
