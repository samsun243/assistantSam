# Scripts Personnalisés

Ce dossier contient vos scripts shell personnalisés que vous pouvez exécuter via l'assistant vocal.

## Utilisation

1. Créez un script shell dans ce dossier :

   ```bash
   nano mon_script.sh
   ```

2. Rendez-le exécutable :

   ```bash
   chmod +x mon_script.sh
   ```

3. Ajoutez une commande dans `config/commandes.json` :

   ```json
   {
     "lance mon script": "scripts/custom_scripts/mon_script.sh"
   }
   ```

4. Utilisez la commande vocale : "lance mon script"

## Exemples

### Script de sauvegarde

```bash
#!/bin/bash
# backup.sh
tar -czf ~/backup-$(date +%Y%m%d).tar.gz ~/Documents
echo "Sauvegarde terminée"
```

### Script de nettoyage

```bash
#!/bin/bash
# cleanup.sh
rm -rf ~/.cache/thumbnails/*
sudo apt autoremove -y
echo "Nettoyage terminé"
```

### Script de mise à jour

```bash
#!/bin/bash
# update.sh
sudo apt update && sudo apt upgrade -y
echo "Mise à jour terminée"
```
