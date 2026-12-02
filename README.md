# School Manager

Application Django de gestion des étudiants et des enseignants avec SQLite.

## Réalisé par

- Nom : Algassimou Diallo
- Classe : APD7

## Première configuration (PowerShell)

Générez une clé secrète une seule fois pour votre compte Windows. La clé n'est
pas affichée par la commande :

```powershell
$djangoKey = python -c "import secrets; print(secrets.token_urlsafe(50))"
setx DJANGO_SECRET_KEY $djangoKey
$env:DJANGO_SECRET_KEY = $djangoKey
```

`setx` rend la variable disponible dans les nouveaux terminaux ; la dernière
ligne la définit aussi dans le terminal courant. Après avoir fermé et rouvert
le terminal, `DJANGO_SECRET_KEY` sera déjà définie.

## Démarrer

En développement local, activez les fichiers statiques afin que Django serve
la feuille de style :

```powershell
$env:DJANGO_DEBUG = "true"
python manage.py migrate
python manage.py runserver
```

Ouvrir `http://127.0.0.1:8000/admin/` pour ajouter et gérer les
étudiants et les enseignants. Les pages sont disponibles sur `/students/` et
`/teachers/`. Pour créer un compte administrateur la première fois, lancez
`python manage.py createsuperuser`.

## Connexion et permissions

Connectez-vous sur `/accounts/login/`. Les pages d'accueil, étudiants et
enseignants nécessitent une connexion ; la page `/about/` reste publique.
Dans l'administration, créez les groupes et attribuez les permissions Django
suivantes, puis ajoutez chaque compte au groupe approprié :

| Groupe | Étudiants | Enseignants |
| --- | --- | --- |
| Consultation | `view_student` | `view_teacher` |
| Enseignants | `view_student`, `add_student`, `change_student` | `view_teacher`, `add_teacher`, `change_teacher` |
| Direction | `view_student`, `add_student`, `change_student`, `delete_student` | `view_teacher`, `add_teacher`, `change_teacher`, `delete_teacher` |

Les emails des enseignants doivent utiliser le domaine `@isepat.edu.sn`.
L'ajout, la modification et la suppression sont aussi contrôlés côté serveur ;
la suppression nécessite une confirmation par formulaire POST.

La base locale `db.sqlite3` est créée par les migrations et ignorée par Git.
Les modèles et l'historique du schéma se trouvent dans les applications
`students` et `teachers`.

`DEBUG` est désactivé par défaut. Ne l'activez pas en production ; configurez
les fichiers statiques à l'aide de `collectstatic` et d'un serveur statique.
