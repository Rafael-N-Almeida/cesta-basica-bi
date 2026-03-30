import re
import scrapy
import w3lib.html


class CestaSpider(scrapy.Spider):
    name = "cesta_basica_giassi"

    start_urls = [
    # ARROZ
    "https://www.giassi.com.br/arroz_branco_tipo_1_giassi_pacote_5kg_4000250/p",
    "https://www.giassi.com.br/arroz_branco_tipo_1_tio_urbano_selecao_especial_pacote_5kg_9810951/p",

    # FEIJÃO
    "https://www.giassi.com.br/feijao_preto_tipo_1_giassi_pacote_1kg_161527/p",
    "https://www.giassi.com.br/feijao_vermelho_tipo_1_caldo_bom_ouro_pacote_1kg_2624800/p",

    # ÓLEO
    "https://www.giassi.com.br/oleo_de_soja_tipo_1_coamo_garrafa_900ml_808598/p",
    "https://www.giassi.com.br/oleo_de_soja_tipo1_soya_garrafa_900ml_3348717/p",

    # AÇÚCAR
    "https://www.giassi.com.br/acucar_refinado_ducula_especial_pacote_1kg_120677/p",
    "https://www.giassi.com.br/acucar_de_coco_qualicoco_vidro_280g_643998/p",

    # CAFÉ
    "https://www.giassi.com.br/cafe_torrado_e_moido_a_vacuo_tradicional_caboclo_pacote_500g_5684650/p",
    "https://www.giassi.com.br/cafe_torrado_em_graos_espresso_forza_lor_gourmet_pacote_500g_798681/p",
   
    # MACARRÃO
    "https://www.giassi.com.br/macarrao_de_semola_espaguete_isabela_pacote_1kg_1712063/p",
   
    # FARINHA DE MILHO
    "https://www.giassi.com.br/farinha_de_milho_flocao_sinha_pacote_500g_431028/p",
    "https://www.giassi.com.br/farinha_de_milho_amarela_yoki_pacote_500g_3393186/p"
   
    # SAL
    "https://www.giassi.com.br/sal_refinado_tradicional_zizo_pacote_1kg_5131480/p",
    "https://www.giassi.com.br/sal_rosa_do_himalaia_fino_integral_smart_pouch_1kg_726702/p"
]

    custom_settings = {
        "DOWNLOAD_DELAY": 2,
        "RANDOMIZE_DOWNLOAD_DELAY": True,
        "CONCURRENT_REQUESTS": 1,
        "LOG_FILE": "scrapy_output.log",
        "HTTPCACHE_ENABLED": True,
        "HTTPCACHE_EXPIRATION_SECS": 86400,
        "HTTPCACHE_DIR": "cache",
        "HTTPCACHE_IGNORE_HTTP_CODES": [404, 500, 502, 503],
        "FEEDS": {
            "produtos_giassi.json": {
                "format": "json",
                "encoding": "utf8",
                "indent": 4
            }
        }
    }

    def parse(self, response):
        yield self.parse_info_produto(response)

    def parse_info_produto(self, response):
        nome = self.extrair_nome(response)
        referencia = self.extrair_referencia(response)
        categoria = self.extrair_categoria(response, nome)
        embalagem = self.extrair_embalagem(nome)
        preco = self.extrair_preco(response)

        return {
            "nome": nome,
            "referencia": referencia,
            "categoria": categoria,
            "embalagem": embalagem,
            "preco": preco,
            "url": response.url
        }

    def limpar_texto(self, texto):
        if not texto:
            return None
        texto = w3lib.html.remove_tags(texto)
        texto = re.sub(r"\s+", " ", texto).strip()
        return texto

    def extrair_nome(self, response):
        candidatos = [
            '//h1/text()',
            '//meta[@property="og:title"]/@content',
            '//title/text()'
        ]

        for xp in candidatos:
            valor = response.xpath(xp).get()
            if valor:
                return self.limpar_texto(valor)

        return "Nome não encontrado"

    def extrair_referencia(self, response):
        texto = response.xpath("string(//body)").get()
        if not texto:
            return None

        match = re.search(r"Refer[êe]ncia:\s*(\d+)", texto, re.IGNORECASE)
        if match:
            return match.group(1)

        return None

    def extrair_categoria(self, response, nome):
        breadcrumbs = response.xpath('//a/text()').getall()
        breadcrumbs = [self.limpar_texto(x) for x in breadcrumbs if self.limpar_texto(x)]

        categorias_validas = []
        ignorar = {
            "Compra rápida",
            "Lista de compras",
            "Institucional",
            "Ofertas",
            "Ajuda",
            "Atendimento"
        }

        for item in breadcrumbs:
            if item not in ignorar and item != nome:
                categorias_validas.append(item)

        if categorias_validas:
            return " > ".join(categorias_validas[:4])

        return "Categoria não encontrada"

    def extrair_embalagem(self, nome):
        if not nome:
            return None

        nome = nome.lower()
        padroes = [
            r'(\d+(?:[.,]\d+)?)\s*kg',
            r'(\d+(?:[.,]\d+)?)\s*g',
            r'(\d+(?:[.,]\d+)?)\s*l',
            r'(\d+(?:[.,]\d+)?)\s*ml'
        ]

        for padrao in padroes:
            match = re.search(padrao, nome)
            if match:
                unidade = re.search(r'kg|g|l|ml', match.group(0)).group(0)
                valor = match.group(1).replace(",", ".")
                return f"{valor} {unidade}"

        return None

    def extrair_preco(self, response):
        html = response.text

        candidatos_xpath = [
            '//meta[@property="product:price:amount"]/@content',
            '//meta[@itemprop="price"]/@content',
            '//meta[@name="price"]/@content',
            '//*[contains(@class,"price")]/text()',
            '//*[contains(@class,"preco")]/text()'
        ]

        for xp in candidatos_xpath:
            valores = response.xpath(xp).getall()
            for valor in valores:
                preco = self.converter_preco(valor)
                if preco is not None:
                    return preco

        match = re.search(r'R\$\s*(\d+[.,]\d{2})', html)
        if match:
            return self.converter_preco(match.group(1))

        return None

    def converter_preco(self, valor):
        if valor is None:
            return None

        valor = str(valor).strip()
        match = re.search(r'(\d+[.,]\d{2})', valor)
        if not match:
            return None

        numero = match.group(1)

        if "," in numero and "." in numero:
            numero = numero.replace(".", "").replace(",", ".")
        else:
            numero = numero.replace(",", ".")

        try:
            return float(numero)
        except ValueError:
            return None