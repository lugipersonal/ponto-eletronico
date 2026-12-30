#!/bin/bash

echo ""
echo "╔═══════════════════════════════════════════════════╗"
echo "║          🕐 Ponto Eletrônico - Servidor           ║"
echo "║    Sistema de Controle de Entrada e Saída        ║"
echo "╚═══════════════════════════════════════════════════╝"
echo ""

cd "$(dirname "$0")"

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Erro: Python não encontrado!"
    echo ""
    echo "Instale Python com:"
    echo "  MacOS: brew install python3"
    echo "  Ubuntu/Debian: sudo apt-get install python3"
    echo "  Fedora: sudo dnf install python3"
    echo ""
    exit 1
fi

# Iniciar servidor
echo "✅ Iniciando servidor..."
echo ""

python3 server.py
