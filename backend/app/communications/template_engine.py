from pathlib import Path


class TemplateEngine:

    BASE = Path(__file__).parent / "templates"

    @classmethod
    def render(

        cls,

        template: str,

        valores: dict,

    ):

        html = (

            cls.BASE / template

        ).read_text(

            encoding="utf-8"

        )

        for key, value in valores.items():

            html = html.replace(

                "{{" + key + "}}",

                str(value),

            )

        return html