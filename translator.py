"""
Tradutor — usa Google Translate via deep_translator (gratuito, sem chave de API).
Fallback automático para tradução offline com argostranslate se disponível.
"""

import config

try:
    from deep_translator import GoogleTranslator
    _GOOGLE_AVAILABLE = True
except ImportError:
    _GOOGLE_AVAILABLE = False

try:
    import argostranslate.package
    import argostranslate.translate
    _ARGOS_AVAILABLE = True
except ImportError:
    _ARGOS_AVAILABLE = False


class Translator:
    def __init__(self):
        self.mode = "none"

        if _GOOGLE_AVAILABLE:
            self.google = GoogleTranslator(
                source=config.SOURCE_LANG,
                target=config.TARGET_LANG,
            )
            self.mode = "google"
            print("[Tradutor] Usando Google Translate (gratuito, requer internet).")

        elif _ARGOS_AVAILABLE:
            self._setup_argos()
            self.mode = "argos"
            print("[Tradutor] Usando ArgosTranslate (offline, gratuito).")

        else:
            print("[Tradutor] AVISO: nenhuma engine de tradução encontrada.")
            print("           Execute: pip install deep-translator")

    def _setup_argos(self):
        """Baixa pacote de idioma se necessário."""
        argostranslate.package.update_package_index()
        available = argostranslate.package.get_available_packages()
        pkg = next(
            (p for p in available if p.from_code == config.SOURCE_LANG and p.to_code == config.TARGET_LANG),
            None,
        )
        if pkg:
            installed = argostranslate.package.get_installed_packages()
            already = any(
                p.from_code == config.SOURCE_LANG and p.to_code == config.TARGET_LANG
                for p in installed
            )
            if not already:
                print("[ArgosTranslate] Baixando pacote en→pt (~100MB)...")
                argostranslate.package.install_from_path(pkg.download())
                print("[ArgosTranslate] Pacote instalado.")

    def translate(self, text: str) -> str:
        if not text:
            return ""

        try:
            if self.mode == "google":
                return self.google.translate(text) or text
            elif self.mode == "argos":
                return argostranslate.translate.translate(
                    text, config.SOURCE_LANG, config.TARGET_LANG
                )
        except Exception as e:
            print(f"[Tradutor] Erro: {e}")

        return text  # retorna original se falhar
