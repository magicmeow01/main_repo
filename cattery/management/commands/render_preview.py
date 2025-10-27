import os
from pathlib import Path
import shutil

from django.core.management.base import BaseCommand
from django.test import Client
from django.conf import settings


class Command(BaseCommand):
    help = 'Rendert een statische preview van de homepage zonder een server te starten.'

    def handle(self, *args, **options):
        base = Path(settings.BASE_DIR)
        out_dir = base / 'build_preview'
        static_out = out_dir / 'static'
        media_out = out_dir / 'media'
        static_out.mkdir(parents=True, exist_ok=True)
        media_out.mkdir(parents=True, exist_ok=True)

        # Render homepage via Django test client
        client = Client()
        response = client.get('/')
        html = response.content.decode('utf-8')

        # Rebase static/media URLs for file:// viewing
        html = html.replace('href="/static/', 'href="static/')
        html = html.replace('src="/static/', 'src="static/')
        html = html.replace('src="/media/', 'src="media/')

        # Write HTML
        (out_dir / 'index.html').write_text(html, encoding='utf-8')

        # Copy CSS
        css_src = base / 'cattery' / 'static' / 'css' / 'tailwind.css'
        css_dst = static_out / 'css'
        css_dst.mkdir(parents=True, exist_ok=True)
        if css_src.exists():
            shutil.copy2(css_src, css_dst / 'tailwind.css')
        else:
            self.stdout.write(self.style.WARNING('Geen Tailwind CSS gevonden. Run: npm run build'))

        # Copy design images if present
        design_src = base / 'static' / 'images' / 'design'
        design_dst = static_out / 'images' / 'design'
        if design_src.exists():
            shutil.copytree(design_src, design_dst, dirs_exist_ok=True)

        # Copy media (cats)
        media_src = base / 'media'
        if media_src.exists():
            shutil.copytree(media_src, media_out, dirs_exist_ok=True)

        self.stdout.write(self.style.SUCCESS(f'Preview gegenereerd: {out_dir / "index.html"}'))

