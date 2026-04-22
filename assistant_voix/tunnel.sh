#!/bin/bash
# Assistant Vocal - Script de Tunnel Sécurisé (HTTPS)
# Ce script permet d'accéder à l'assistant depuis votre portable avec le micro activé.

PORT=5000
REMOTE_HOST="nokey@localhost.run"

echo "--------------------------------------------------------"
echo "🌐 DÉMARRAGE DU TUNNEL SÉCURISÉ (HTTPS)"
echo "--------------------------------------------------------"
echo "ℹ️  Instruction : Une fois connecté, une adresse 'https://...' apparaîtra."
echo "ℹ️  Copiez cette adresse dans votre navigateur mobile."
echo "ℹ️  Appuyez sur CTRL+C pour arrêter le tunnel."
echo "--------------------------------------------------------"

## Use autossh (preferred) to keep the reverse tunnel alive. If autossh
## is not installed, fall back to an ssh loop that restarts the tunnel on failure.

	AUTOSSH_GATETIME=0 autossh -M 0 -o "ServerAliveInterval=10" -o "ServerAliveCountMax=3" -o "ExitOnForwardFailure=yes" -R 80:localhost:$PORT $REMOTE_HOST 2>&1 | tee >(grep -oE 'https://[a-zA-Z0-9.-]+\.lhr\.(life|pro|run)' --line-buffered > /home/samson/argentIA/data/tunnel_url.txt)
else
	echo "⚠️  autossh non trouvé — utilisation d'une boucle de redémarrage ssh"
	while true; do
		echo "$(date '+%Y-%m-%d %H:%M:%S') — Lancement du tunnel via ssh..."
		echo "ℹ️  L'adresse 'https://...' apparaîtra ci-dessous."
		ssh -R 80:localhost:$PORT -o ServerAliveInterval=10 -o ServerAliveCountMax=3 -o ExitOnForwardFailure=yes $REMOTE_HOST 2>&1 | tee >(grep -oE 'https://[a-zA-Z0-9.-]+\.lhr\.(life|pro|run)' --line-buffered > /home/samson/argentIA/data/tunnel_url.txt)
		EXIT=$?
		echo "$(date '+%Y-%m-%d %H:%M:%S') — Tunnel ssh arrêté (exit code $EXIT). Restart dans 5s..."
		sleep 5
	done
fi
