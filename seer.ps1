# SEER PowerShell wrapper
# Agrega esto a tu perfil de PowerShell: notepad $PROFILE

function seer {
    python -m seer.cli.app $args
}
