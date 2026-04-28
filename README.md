# Sistema de Controle de Estoque

Sistema desktop em Python desenvolvido para suprir uma necessidade real de uma empresa do ramo industrial: o controle de estoque de um segundo barracão alugado para ampliar a capacidade de armazenamento.

> Projeto criado por iniciativa própria como aluno de Análise e Desenvolvimento de Sistemas, atuando na área de logística da empresa.

---

## Sobre o projeto

A empresa precisava de um controle organizado para entrada e saída de mercadorias do novo barracão, mas o ambiente Windows corporativo trazia algumas limitações práticas:

- Sem permissão para executar programas como administrador
- Uso obrigatório do Python distribuído pela Microsoft Store
- Restrições de bibliotecas e dependências externas

A solução foi um sistema desktop simples, estável e funcional, construído com bibliotecas nativas e instalado em ambiente virtual sem necessidade de privilégios de admin.

---

## Funcionalidades

- Sistema de **login com níveis de acesso** (admin / usuário comum)
- **CRUD completo** de produtos no estoque
- Módulo específico para **produtos químicos**
- **Exportação de relatórios** em Excel e PDF
- **Backup automatizado** do banco de dados
- Interface gráfica em **tema dark / corporate**, limpa e funcional
- Arquitetura **modular** com separação clara de responsabilidades

---

## Tecnologias

- **Python 3** — linguagem principal
- **Tkinter / ttk** — interface gráfica nativa
- **SQLite** — banco de dados embarcado
- **openpyxl** — geração de relatórios em Excel
- **ReportLab** — geração de relatórios em PDF
- **venv** — ambiente virtual isolado

---

## Estrutura do projeto

```
SistemaBrBrasil/
├── main.py                  # Ponto de entrada da aplicação
├── modules/
│   ├── database.py          # Conexão e configuração do SQLite
│   ├── ui_login.py          # Tela de login
│   ├── ui_main.py           # Tela principal do sistema
│   ├── estoque.py           # Lógica de controle de estoque
│   ├── quimicos.py          # Módulo de produtos químicos
│   ├── users.py             # Gerenciamento de usuários
│   ├── backup.py            # Backup do banco de dados
│   ├── export_excel.py      # Exportação para Excel
│   └── export_pdf.py        # Exportação para PDF
├── database/                # Banco de dados SQLite
├── exports/                 # Relatórios gerados
├── assets/                  # Recursos (ícones, imagens)
└── requirements.txt         # Dependências do projeto
```

---

## Como executar

### Pré-requisitos

- Python 3.10 ou superior

### Passos

```bash
# Clonar o repositório
git clone https://github.com/mvitorluna/sistema-controle-estoque.git
cd sistema-controle-estoque

# Criar e ativar ambiente virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS

# Instalar dependências
pip install -r requirements.txt

# Executar
python main.py
```

---

## Decisões técnicas

- **Tkinter nativo** em vez de bibliotecas externas pesadas, garantindo estabilidade e compatibilidade no ambiente corporativo restrito.
- **SQLite** em arquivo local — sem necessidade de servidor, simples de manter e fazer backup.
- **Arquitetura modular** com cada responsabilidade em seu próprio módulo, facilitando manutenção e evolução.
- **Ambiente virtual (venv)** isolando dependências e evitando conflitos com o Python global do sistema.

---

## Aprendizados

Mais do que programar, esse projeto me ensinou a:

- Entender uma **necessidade real do negócio** antes de pensar em código
- Lidar com **limitações de ambiente** (restrições corporativas, sem admin)
- Diagnosticar e resolver **conflitos de dependências**
- Entregar uma **solução funcional** mesmo fora do "cenário ideal"

---

## Autor

**Marcos Vitor Oliveira de Luna**
Estudante de Análise e Desenvolvimento de Sistemas — Universidade Positivo

- LinkedIn: [vitor-luna-a938a6273](https://www.linkedin.com/in/vitor-luna-a938a6273)
- GitHub: [@mvitorluna](https://github.com/mvitorluna)

---

## Licença

Este projeto está sob a licença MIT — veja o arquivo [LICENSE](LICENSE) para detalhes.
