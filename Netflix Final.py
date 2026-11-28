from pathlib import Path
import io
import json
import re
import unicodedata
import urllib.request
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, quote_plus
from tkinter import messagebox

import customtkinter as ctk
import pandas as pd
from PIL import Image, ImageOps


def cargar_datos():
    ruta = Path(__file__).resolve().parent / "NetFlix.csv"
    datos = pd.read_csv(ruta)
    columnas_base = ["title", "type", "genres", "rating", "release_year", "country", "cast"]
    if "description" in datos.columns:
        columnas_base.append("description")
    datos = datos[columnas_base].copy()
    datos["country"] = datos["country"].fillna("Unknown")
    datos["cast"] = datos["cast"].fillna("Unknown")
    datos["rating"] = datos["rating"].fillna("Not Rated")
    if "description" in datos.columns:
        datos["description"] = datos["description"].fillna("Sin descripción disponible.")
    return datos.drop_duplicates().reset_index(drop=True)


def recomendar(df, tipo="", genero="", clasificacion="", anio="", pais="", actor=""):
    resultados = df.copy()
    resultados["coincidencias"] = 0

    preferencias = {
        "type": tipo,
        "genres": genero,
        "rating": clasificacion,
        "release_year": anio,
        "country": pais,
        "cast": actor
    }

    for columna, valor in preferencias.items():
        valor = str(valor).strip().lower()
        if valor:
            if columna == "cast":
                resultados["coincidencias"] += (
                    resultados[columna].str.lower().str.contains(valor, regex=False).astype(int)
                )
            else:
                resultados["coincidencias"] += resultados[columna].apply(
                    lambda dato: valor in [elemento.strip().lower() for elemento in str(dato).split(",")]
                ).astype(int)

    resultados = resultados[resultados["coincidencias"] > 0]
    return resultados.sort_values(by="coincidencias", ascending=False, kind="stable").head(10)


def obtener_opciones(df, columna):
    valores = {elemento.strip() for dato in df[columna] for elemento in str(dato).split(",")}
    valores.discard("Unknown")
    valores.discard("")
    return [""] + sorted(valores)


TIPOS = {'Movie': 'Película', 'TV Show': 'Serie'}

GENEROS = {'Action & Adventure': 'Acción y aventura',
 'Anime Features': 'Películas de anime',
 'Anime Series': 'Series de anime',
 'British TV Shows': 'Series británicas',
 'Children & Family Movies': 'Películas infantiles y familiares',
 'Classic & Cult TV': 'Series clásicas y de culto',
 'Classic Movies': 'Películas clásicas',
 'Comedies': 'Comedias',
 'Crime TV Shows': 'Series de crimen',
 'Cult Movies': 'Películas de culto',
 'Documentaries': 'Documentales',
 'Docuseries': 'Series documentales',
 'Dramas': 'Dramas',
 'Faith & Spirituality': 'Fe y espiritualidad',
 'Horror Movies': 'Películas de terror',
 'Independent Movies': 'Películas independientes',
 'International Movies': 'Películas internacionales',
 'International TV Shows': 'Series internacionales',
 "Kids' TV": 'Series infantiles',
 'Korean TV Shows': 'Series coreanas',
 'LGBTQ Movies': 'Películas LGBTQ',
 'Movies': 'Películas',
 'Music & Musicals': 'Música y musicales',
 'Reality TV': 'Telerrealidad',
 'Romantic Movies': 'Películas románticas',
 'Romantic TV Shows': 'Series románticas',
 'Sci-Fi & Fantasy': 'Ciencia ficción y fantasía',
 'Science & Nature TV': 'Series de ciencia y naturaleza',
 'Spanish-Language TV Shows': 'Series en español',
 'Sports Movies': 'Películas de deportes',
 'Stand-Up Comedy': 'Comedia en vivo',
 'Stand-Up Comedy & Talk Shows': 'Comedia en vivo y entrevistas',
 'TV Action & Adventure': 'Series de acción y aventura',
 'TV Comedies': 'Series de comedia',
 'TV Dramas': 'Series dramáticas',
 'TV Horror': 'Series de terror',
 'TV Mysteries': 'Series de misterio',
 'TV Sci-Fi & Fantasy': 'Series de ciencia ficción y fantasía',
 'TV Shows': 'Series',
 'TV Thrillers': 'Series de suspenso',
 'Teen TV Shows': 'Series juveniles',
 'Thrillers': 'Suspenso'}

PAISES = {'Afghanistan': 'Afganistán',
 'Albania': 'Albania',
 'Algeria': 'Argelia',
 'Angola': 'Angola',
 'Argentina': 'Argentina',
 'Armenia': 'Armenia',
 'Australia': 'Australia',
 'Austria': 'Austria',
 'Azerbaijan': 'Azerbaiyán',
 'Bahamas': 'Bahamas',
 'Bangladesh': 'Bangladés',
 'Belarus': 'Bielorrusia',
 'Belgium': 'Bélgica',
 'Bermuda': 'Bermudas',
 'Botswana': 'Botsuana',
 'Brazil': 'Brasil',
 'Bulgaria': 'Bulgaria',
 'Cambodia': 'Camboya',
 'Canada': 'Canadá',
 'Cayman Islands': 'Islas Caimán',
 'Chile': 'Chile',
 'China': 'China',
 'Colombia': 'Colombia',
 'Croatia': 'Croacia',
 'Cuba': 'Cuba',
 'Cyprus': 'Chipre',
 'Czech Republic': 'Chequia',
 'Denmark': 'Dinamarca',
 'Dominican Republic': 'República Dominicana',
 'East Germany': 'Alemania Oriental',
 'Ecuador': 'Ecuador',
 'Egypt': 'Egipto',
 'Finland': 'Finlandia',
 'France': 'Francia',
 'Georgia': 'Georgia',
 'Germany': 'Alemania',
 'Ghana': 'Ghana',
 'Greece': 'Grecia',
 'Guatemala': 'Guatemala',
 'Hong Kong': 'RAE de Hong Kong (China)',
 'Hungary': 'Hungría',
 'Iceland': 'Islandia',
 'India': 'India',
 'Indonesia': 'Indonesia',
 'Iran': 'Irán',
 'Iraq': 'Irak',
 'Ireland': 'Irlanda',
 'Israel': 'Israel',
 'Italy': 'Italia',
 'Jamaica': 'Jamaica',
 'Japan': 'Japón',
 'Jordan': 'Jordania',
 'Kazakhstan': 'Kazajistán',
 'Kenya': 'Kenia',
 'Kuwait': 'Kuwait',
 'Latvia': 'Letonia',
 'Lebanon': 'Líbano',
 'Liechtenstein': 'Liechtenstein',
 'Lithuania': 'Lituania',
 'Luxembourg': 'Luxemburgo',
 'Malawi': 'Malaui',
 'Malaysia': 'Malasia',
 'Malta': 'Malta',
 'Mauritius': 'Mauricio',
 'Mexico': 'México',
 'Mongolia': 'Mongolia',
 'Montenegro': 'Montenegro',
 'Morocco': 'Marruecos',
 'Namibia': 'Namibia',
 'Nepal': 'Nepal',
 'Netherlands': 'Países Bajos',
 'New Zealand': 'Nueva Zelanda',
 'Nicaragua': 'Nicaragua',
 'Nigeria': 'Nigeria',
 'Norway': 'Noruega',
 'Pakistan': 'Pakistán',
 'Panama': 'Panamá',
 'Paraguay': 'Paraguay',
 'Peru': 'Perú',
 'Philippines': 'Filipinas',
 'Poland': 'Polonia',
 'Portugal': 'Portugal',
 'Puerto Rico': 'Puerto Rico',
 'Qatar': 'Catar',
 'Romania': 'Rumanía',
 'Russia': 'Rusia',
 'Samoa': 'Samoa',
 'Saudi Arabia': 'Arabia Saudí',
 'Senegal': 'Senegal',
 'Serbia': 'Serbia',
 'Singapore': 'Singapur',
 'Slovakia': 'Eslovaquia',
 'Slovenia': 'Eslovenia',
 'Somalia': 'Somalia',
 'South Africa': 'Sudáfrica',
 'South Korea': 'Corea del Sur',
 'Soviet Union': 'Unión Soviética',
 'Spain': 'España',
 'Sri Lanka': 'Sri Lanka',
 'Sudan': 'Sudán',
 'Sweden': 'Suecia',
 'Switzerland': 'Suiza',
 'Syria': 'Siria',
 'Taiwan': 'Taiwán',
 'Thailand': 'Tailandia',
 'Turkey': 'Turquía',
 'Uganda': 'Uganda',
 'Ukraine': 'Ucrania',
 'United Arab Emirates': 'Emiratos Árabes Unidos',
 'United Kingdom': 'Reino Unido',
 'United States': 'Estados Unidos',
 'Uruguay': 'Uruguay',
 'Vatican City': 'Ciudad del Vaticano',
 'Venezuela': 'Venezuela',
 'Vietnam': 'Vietnam',
 'West Germany': 'Alemania Occidental',
 'Zimbabwe': 'Zimbabue',
 'Unknown': 'Desconocido'}


def traducir_lista(texto, traducciones):
    return ", ".join(traducciones.get(x.strip(), x.strip()) for x in str(texto).split(","))


def _descargar_bytes(url, timeout=6):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


# ──────────────────────────────────────────────────────────────
#  PORTADAS: solo se acepta una imagen si coincide título y año
# ──────────────────────────────────────────────────────────────
def _norm(texto):
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", t)


def _anio_de(texto):
    m = re.search(r"(\d{4})", str(texto or ""))
    return int(m.group(1)) if m else None


def _json(url, timeout=6):
    return json.loads(_descargar_bytes(url, timeout).decode("utf-8"))


def _imagen(url, timeout=8):
    return Image.open(io.BytesIO(_descargar_bytes(url, timeout))).convert("RGB")


def _dif(anio_a, anio_b):
    return abs(anio_a - anio_b) if anio_a and anio_b else 99


def portada_imdb(titulo, anio, tipo):
    """Principal: buscador de sugerencias de IMDb (gratis, sin clave)."""
    q = quote(titulo.lower().strip(), safe="")
    letra = (re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", titulo.lower()).encode("ascii", "ignore").decode())[:1] or "x")
    datos = _json(f"https://v2.sg.media-imdb.com/suggestion/{letra}/{q}.json")
    peliculas = {"movie", "tvmovie", "tvspecial", "video", "short", "tvshort"}
    series = {"tvseries", "tvminiseries", "tvspecial"}
    validos = peliculas if tipo == "Movie" else series
    cands = []
    for r in datos.get("d", []):
        img = (r.get("i") or {}).get("imageUrl")
        if not img or _norm(r.get("l", "")) != _norm(titulo):
            continue
        if str(r.get("qid", "")).lower() not in validos:
            continue
        cands.append((_dif(r.get("y"), anio), img))
    if not cands:
        return None
    cands.sort(key=lambda c: c[0])
    mejor = cands[0]
    # Con año muy distinto solo se acepta si es la única opción (evita remakes equivocados)
    if mejor[0] > 3 and len(cands) > 1:
        return None
    return _imagen(mejor[1])


def portada_tvmaze(titulo, anio):
    """Series: TVmaze (gratis, sin clave) con coincidencia exacta de nombre."""
    cands = []
    for r in _json(f"https://api.tvmaze.com/search/shows?q={quote_plus(titulo)}"):
        s = r.get("show") or {}
        img = s.get("image") or {}
        url = img.get("original") or img.get("medium")
        if url and _norm(s.get("name", "")) == _norm(titulo):
            cands.append((_dif(_anio_de(s.get("premiered")), anio), url))
    if cands:
        cands.sort(key=lambda c: c[0])
        return _imagen(cands[0][1])
    return None


def portada_itunes_pelicula(titulo, anio):
    """Películas: iTunes con nombre exacto y año a ±1."""
    url = f"https://itunes.apple.com/search?term={quote_plus(titulo)}&media=movie&entity=movie&limit=20"
    cands = []
    for r in _json(url).get("results", []):
        art = r.get("artworkUrl100")
        if art and _norm(r.get("trackName", "")) == _norm(titulo):
            d = _dif(_anio_de(r.get("releaseDate")), anio)
            if d <= 2:
                cands.append((d, art))
    if cands:
        cands.sort(key=lambda c: c[0])
        return _imagen(cands[0][1].replace("100x100bb", "600x600bb"))
    return None


def portada_itunes_serie(titulo, anio):
    url = f"https://itunes.apple.com/search?term={quote_plus(titulo)}&media=tvShow&entity=tvSeason&limit=20"
    for r in _json(url).get("results", []):
        art = r.get("artworkUrl100")
        base = re.split(r",\s*(?:Season|Series|Volume|Part|Book)\b", r.get("collectionName", ""))[0]
        if art and _norm(base) == _norm(titulo):
            return _imagen(art.replace("100x100bb", "600x600bb"))
    return None


def portada_wikipedia(titulo, anio, tipo):
    """Respaldo: imagen principal del artículo de Wikipedia con el mismo título."""
    es_serie = tipo != "Movie"
    consulta = f"{titulo} {'TV series' if es_serie else f'{anio} film'}"
    url = ("https://en.wikipedia.org/w/api.php?action=query&format=json&generator=search"
           f"&gsrsearch={quote_plus(consulta)}&gsrlimit=8&prop=pageimages&piprop=thumbnail&pithumbsize=600")
    paginas = (_json(url).get("query") or {}).get("pages", {})
    for p in sorted(paginas.values(), key=lambda p: p.get("index", 99)):
        thumb = (p.get("thumbnail") or {}).get("source")
        nombre = p.get("title", "")
        if not thumb:
            continue
        base = re.sub(r"\s*\(.*\)\s*$", "", nombre)
        parent = re.search(r"\((.*)\)\s*$", nombre)
        extra = parent.group(1).lower() if parent else ""
        if _norm(base) != _norm(titulo):
            continue
        if es_serie:
            ok = not extra or any(k in extra for k in ("series", "tv", "show"))
        else:
            ok = not extra or ("film" in extra and _dif(_anio_de(extra), anio) <= 1) \
                or ("film" in extra and not _anio_de(extra))
        if ok:
            return _imagen(thumb)
    return None


def buscar_portada(titulo, tipo, anio):
    """Devuelve (imagen o None, hubo_error_de_red)."""
    imdb = lambda t, a: portada_imdb(t, a, tipo)
    wiki = lambda t, a: portada_wikipedia(t, a, tipo)
    if tipo == "Movie":
        fuentes = [("IMDb", imdb), ("iTunes", portada_itunes_pelicula), ("Wikipedia", wiki)]
    else:
        fuentes = [("IMDb", imdb), ("TVmaze", portada_tvmaze), ("iTunes", portada_itunes_serie), ("Wikipedia", wiki)]
    hubo_error = False
    for nombre, fuente in fuentes:
        try:
            img = fuente(titulo, anio)
            if img is not None:
                return img, hubo_error
        except Exception as exc:
            hubo_error = True
            print(f"[portada] {nombre} falló para '{titulo}': {exc}")
    return None, hubo_error


# ──────────────────────────────────────────────────────────────
#  INTERFAZ (customtkinter)
# ──────────────────────────────────────────────────────────────
BG = "#0B0B0B"
SIDEBAR = "#121212"
CARD = "#181818"
CARD_HOVER = "#212121"
CARD_SEL = "#2A1215"
FIELD = "#1F1F1F"
BORDE = "#2C2C2C"
BLANCO = "#F5F5F5"
GRIS = "#9E9E9E"
ROJO = "#E50914"
ROJO_OSC = "#B20710"
FUENTE = "Segoe UI"

COLOR_RATING = {
    "TV-MA": "#B3121B", "R": "#B3121B", "NC-17": "#B3121B", "NR": "#555555",
    "TV-14": "#C46A00", "PG-13": "#C46A00",
    "TV-PG": "#2E7D32", "PG": "#2E7D32", "G": "#2E7D32", "TV-G": "#2E7D32",
    "TV-Y": "#1565C0", "TV-Y7": "#1565C0", "TV-Y7-FV": "#1565C0",
}

TIPOS_UI = {"Todos": "", "Película": "Movie", "Serie": "TV Show"}
CUALQUIERA = "Cualquier opción"


def fnt(size, bold=False):
    return ctk.CTkFont(family=FUENTE, size=size, weight="bold" if bold else "normal")


_PH = {}


def placeholder(w, h):
    if (w, h) not in _PH:
        _PH[(w, h)] = ctk.CTkImage(Image.new("RGB", (w * 2, h * 2), "#2A0A0D"), size=(w, h))
    return _PH[(w, h)]


def poner_placeholder(lbl, w, h, texto="N", size=22):
    lbl.configure(image=placeholder(w, h), text=texto, text_color=ROJO, font=fnt(size, True))


def poner_foto(lbl, pil, w, h):
    img = ImageOps.fit(pil, (w * 2, h * 2), Image.Resampling.LANCZOS)
    lbl.configure(image=ctk.CTkImage(img, size=(w, h)), text="")


def construir_mapa(opciones, traducciones):
    """Devuelve (mapa visible->original, lista de nombres visibles)."""
    mapa = {CUALQUIERA: ""}
    for original in opciones:
        if not original:
            continue
        visible = traducciones.get(original, original)
        if visible in mapa:
            visible = f"{visible} ({original})"
        mapa[visible] = original
    return mapa


class Selector(ctk.CTkFrame):
    """Botón que abre una ventana con buscador (ideal para listas largas)."""

    def __init__(self, master, titulo, nombres):
        super().__init__(master, fg_color="transparent")
        self.titulo = titulo
        self.nombres = nombres
        self.valor = CUALQUIERA
        self.popup = None
        self.boton = ctk.CTkButton(
            self, text=f"{CUALQUIERA}   ▾", anchor="w", height=38, corner_radius=8,
            fg_color=FIELD, hover_color="#2A2A2A", border_width=1, border_color="#333333",
            text_color=BLANCO, font=fnt(13), command=self.abrir,
        )
        self.boton.pack(fill="x")

    def get(self):
        return self.valor

    def set(self, valor):
        self.valor = valor
        self.boton.configure(text=f"{valor}   ▾", text_color=BLANCO if valor == CUALQUIERA else "#FFFFFF")

    def abrir(self):
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.focus()
            return
        p = ctk.CTkToplevel(self)
        self.popup = p
        p.title(self.titulo)
        p.configure(fg_color=SIDEBAR)
        p.resizable(False, False)
        x = self.boton.winfo_rootx()
        y = self.boton.winfo_rooty() + self.boton.winfo_height() + 4
        p.geometry(f"{max(self.boton.winfo_width(), 300)}x420+{x}+{y}")
        p.transient(self.winfo_toplevel())

        buscador = ctk.CTkEntry(p, placeholder_text=f"Buscar en {self.titulo.lower()}…", height=36,
                                fg_color=FIELD, border_color="#333333", corner_radius=8, font=fnt(13))
        buscador.pack(fill="x", padx=12, pady=(12, 8))
        lista = ctk.CTkScrollableFrame(p, fg_color="transparent")
        lista.pack(fill="both", expand=True, padx=6, pady=(0, 8))

        def elegir(valor):
            self.set(valor)
            p.destroy()

        def llenar(*_):
            for w in lista.winfo_children():
                w.destroy()
            filtro = buscador.get().strip().casefold()
            coinc = [n for n in self.nombres if filtro in n.casefold()][:80]
            if not coinc:
                ctk.CTkLabel(lista, text="Sin resultados", text_color=GRIS, font=fnt(12)).pack(pady=20)
            for n in coinc:
                activo = n == self.valor
                ctk.CTkButton(
                    lista, text=n, anchor="w", height=32, corner_radius=6, font=fnt(13),
                    fg_color=ROJO_OSC if activo else "transparent", hover_color="#2A2A2A",
                    text_color=BLANCO, command=lambda v=n: elegir(v),
                ).pack(fill="x", pady=1, padx=4)

        buscador.bind("<KeyRelease>", llenar, add="+")
        p.bind("<Escape>", lambda e: p.destroy())
        llenar()

        def enfocar():
            try:
                p.grab_set()
                buscador.focus()
            except Exception:
                pass

        p.after(200, enfocar)


class Tarjeta(ctk.CTkFrame):
    """Tarjeta de resultado con portada, título, clasificación y barra de compatibilidad."""

    def __init__(self, master, app, fila, puntos, total):
        super().__init__(master, fg_color=CARD, corner_radius=14, border_width=1, border_color=BORDE)
        self.app = app
        self.fila = fila
        self.seleccionado = False
        self.columnconfigure(1, weight=1)

        self.poster = ctk.CTkLabel(self, text="", width=64, height=92, compound="center")
        self.poster.grid(row=0, column=0, rowspan=3, padx=(12, 14), pady=12)
        poner_placeholder(self.poster, 64, 92, "N", 20)

        ctk.CTkLabel(self, text=fila["title"], font=fnt(15, True), text_color=BLANCO,
                     anchor="w", justify="left", wraplength=420).grid(row=0, column=1, sticky="w", pady=(14, 0))

        tipo_es = TIPOS.get(fila["type"], fila["type"])
        generos = traducir_lista(fila["genres"], GENEROS).split(", ")[0]
        ctk.CTkLabel(self, text=f"{fila['release_year']}  ·  {tipo_es}  ·  {generos}", font=fnt(12),
                     text_color=GRIS, anchor="w").grid(row=1, column=1, sticky="w", pady=(2, 0))

        inferior = ctk.CTkFrame(self, fg_color="transparent")
        inferior.grid(row=2, column=1, sticky="w", pady=(8, 12))
        ctk.CTkLabel(inferior, text=fila["rating"], width=52, height=22, corner_radius=6,
                     fg_color=COLOR_RATING.get(fila["rating"], "#444444"), text_color=BLANCO,
                     font=fnt(11, True)).pack(side="left")
        barra = ctk.CTkProgressBar(inferior, width=150, height=8, progress_color=ROJO, fg_color="#2B2B2B")
        barra.set(puntos / total)
        barra.pack(side="left", padx=(14, 10))
        ctk.CTkLabel(inferior, text=f"{puntos / total:.0%} compatible", font=fnt(12, True),
                     text_color="#E8E8E8").pack(side="left")

        self._enlazar(self)

    def _enlazar(self, w):
        w.bind("<Button-1>", lambda e: self.app.seleccionar(self), add="+")
        w.bind("<Enter>", self._entra, add="+")
        w.bind("<Leave>", self._sale, add="+")
        for hijo in w.winfo_children():
            self._enlazar(hijo)

    def _entra(self, e=None):
        if not self.seleccionado:
            self.configure(fg_color=CARD_HOVER)

    def _sale(self, e=None):
        if not self.seleccionado:
            self.configure(fg_color=CARD)

    def marcar(self, activo):
        self.seleccionado = activo
        self.configure(fg_color=CARD_SEL if activo else CARD, border_color=ROJO if activo else BORDE)


class App(ctk.CTk):
    def __init__(self, df):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.df = df
        self.cache = {}
        self.pool = ThreadPoolExecutor(max_workers=4)
        self.titulo_actual = ""
        self.tarjetas = []
        self.tarjeta_sel = None

        self.title("Netflix | Sistema de recomendación")
        self.geometry("1400x840")
        self.minsize(1200, 760)
        self.configure(fg_color=BG)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.protocol("WM_DELETE_WINDOW", self.cerrar)

        self._crear_sidebar()
        self._crear_centro()
        self._crear_detalle()
        self.bind("<Return>", lambda e: self.buscar())
        self.mostrar_vacio("🍿", "Elige tus gustos y pulsa Buscar",
                           "Puedes combinar tipo, género, país, año o actor.")

    # ── Sidebar ──────────────────────────────────────────────
    def _crear_sidebar(self):
        sb = ctk.CTkFrame(self, width=330, fg_color=SIDEBAR, corner_radius=0)
        sb.grid(row=0, column=0, sticky="nsw")
        sb.grid_propagate(False)
        sb.pack_propagate(False)

        ctk.CTkLabel(sb, text="NETFLIX", font=fnt(34, True), text_color=ROJO).pack(anchor="w", padx=24, pady=(26, 0))
        ctk.CTkLabel(sb, text="Encuentra tu próxima película o serie", font=fnt(13),
                     text_color=GRIS).pack(anchor="w", padx=24, pady=(0, 18))

        def etiqueta(texto):
            ctk.CTkLabel(sb, text=texto, font=fnt(13, True), text_color="#E0E0E0").pack(anchor="w", padx=24, pady=(10, 4))

        etiqueta("🎬  Tipo")
        self.seg_tipo = ctk.CTkSegmentedButton(
            sb, values=list(TIPOS_UI), height=36, font=fnt(13, True), fg_color=FIELD,
            selected_color=ROJO, selected_hover_color=ROJO_OSC, unselected_color=FIELD,
            unselected_hover_color="#2C2C2C", text_color=BLANCO,
        )
        self.seg_tipo.set("Todos")
        self.seg_tipo.pack(fill="x", padx=24)

        self.mapas = {}
        self.selectores = {}
        definiciones = [
            ("genero", "🎭  Género", obtener_opciones(self.df, "genres"), GENEROS, True),
            ("clasif", "🔞  Clasificación", obtener_opciones(self.df, "rating"), {}, True),
            ("anio", "📅  Año", [""] + [str(a) for a in sorted(self.df["release_year"].unique(), reverse=True)], {}, False),
            ("pais", "🌐  País", obtener_opciones(self.df, "country"), PAISES, True),
        ]
        for clave, titulo, opciones, trad, ordenar in definiciones:
            mapa = construir_mapa(opciones, trad)
            nombres = list(mapa)
            if ordenar:
                nombres = [CUALQUIERA] + sorted(nombres[1:], key=str.casefold)
            self.mapas[clave] = mapa
            etiqueta(titulo)
            sel = Selector(sb, titulo.split("  ")[1], nombres)
            sel.pack(fill="x", padx=24)
            self.selectores[clave] = sel

        etiqueta("🔍  Elenco")
        self.entrada_actor = ctk.CTkEntry(sb, placeholder_text="Ej. Adam Sandler", height=38, corner_radius=8,
                                          fg_color=FIELD, border_color="#333333", font=fnt(13))
        self.entrada_actor.pack(fill="x", padx=24)

        ctk.CTkButton(sb, text="Buscar recomendaciones", height=46, corner_radius=10, font=fnt(15, True),
                      fg_color=ROJO, hover_color=ROJO_OSC, command=self.buscar).pack(fill="x", padx=24, pady=(24, 8))
        ctk.CTkButton(sb, text="Limpiar selección", height=38, corner_radius=10, font=fnt(13),
                      fg_color="transparent", border_width=1, border_color="#3A3A3A", hover_color="#232323",
                      text_color="#CFCFCF", command=self.limpiar).pack(fill="x", padx=24)

        ctk.CTkLabel(sb, text=f"{len(self.df):,} títulos en el catálogo", font=fnt(12),
                     text_color="#6E6E6E").pack(side="bottom", pady=16)

    # ── Centro: resultados ───────────────────────────────────
    def _crear_centro(self):
        centro = ctk.CTkFrame(self, fg_color="transparent")
        centro.grid(row=0, column=1, sticky="nsew", padx=24, pady=22)
        centro.grid_rowconfigure(1, weight=1)
        centro.grid_columnconfigure(0, weight=1)

        cab = ctk.CTkFrame(centro, fg_color="transparent")
        cab.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(cab, text="Recomendaciones", font=fnt(26, True), text_color=BLANCO).pack(anchor="w")
        self.estado = ctk.CTkLabel(cab, text="Selecciona tus preferencias para comenzar.", font=fnt(13),
                                   text_color=GRIS)
        self.estado.pack(anchor="w", pady=(2, 0))

        self.lista = ctk.CTkScrollableFrame(centro, fg_color="transparent", scrollbar_button_color="#333333",
                                            scrollbar_button_hover_color="#4A4A4A")
        self.lista.grid(row=1, column=0, sticky="nsew")

    # ── Derecha: detalle ─────────────────────────────────────
    def _crear_detalle(self):
        det = ctk.CTkScrollableFrame(self, width=370, fg_color=SIDEBAR, corner_radius=0,
                                     scrollbar_button_color="#333333", scrollbar_button_hover_color="#4A4A4A")
        det.grid(row=0, column=2, sticky="nsew")

        self.poster_det = ctk.CTkLabel(det, text="", width=230, height=330, compound="center")
        self.poster_det.pack(pady=(24, 14))
        poner_placeholder(self.poster_det, 230, 330, "N", 48)

        self.lbl_titulo = ctk.CTkLabel(det, text="Sin selección", font=fnt(21, True), text_color=BLANCO,
                                       wraplength=320, justify="left", anchor="w")
        self.lbl_titulo.pack(anchor="w", padx=18)

        meta = ctk.CTkFrame(det, fg_color="transparent")
        meta.pack(anchor="w", padx=18, pady=(8, 0))
        self.badge = ctk.CTkLabel(meta, text="", width=52, height=22, corner_radius=6, fg_color="#444444",
                                  text_color=BLANCO, font=fnt(11, True))
        self.lbl_meta = ctk.CTkLabel(meta, text="Elige un título de la lista", font=fnt(13), text_color=GRIS)
        self.lbl_meta.pack(side="left")

        self.chips = ctk.CTkFrame(det, fg_color="transparent")
        self.chips.pack(anchor="w", padx=18, pady=(10, 0))

        self.btn_netflix = ctk.CTkButton(det, text="Ver en Netflix", height=44, corner_radius=10, font=fnt(14, True),
                                         fg_color=ROJO, hover_color=ROJO_OSC, command=self.abrir_en_netflix)
        self.btn_netflix.pack(fill="x", padx=18, pady=(16, 6))

        def bloque(titulo):
            ctk.CTkLabel(det, text=titulo, font=fnt(14, True), text_color="#E8E8E8").pack(anchor="w", padx=18, pady=(14, 2))
            lbl = ctk.CTkLabel(det, text="", font=fnt(13), text_color="#BDBDBD", wraplength=320,
                               justify="left", anchor="w")
            lbl.pack(anchor="w", padx=18)
            return lbl

        self.lbl_sinopsis = bloque("Sinopsis")
        self.lbl_pais = bloque("País")
        self.lbl_elenco = bloque("Elenco")
        self.reset_detalle()

    def reset_detalle(self):
        self.titulo_actual = ""
        poner_placeholder(self.poster_det, 230, 330, "N", 48)
        self.lbl_titulo.configure(text="Sin selección")
        self.lbl_meta.configure(text="Elige un título de la lista")
        self.badge.pack_forget()
        self.poner_chips([])
        self.lbl_sinopsis.configure(text="Selecciona una recomendación para ver su ficha completa.")
        self.lbl_pais.configure(text="—")
        self.lbl_elenco.configure(text="—")
        self.btn_netflix.configure(state="disabled", fg_color="#3A3A3A")

    def poner_chips(self, textos):
        for w in self.chips.winfo_children():
            w.destroy()
        fila, largo = None, 0
        for t in textos[:4]:
            if fila is None or largo + len(t) + 3 > 34:
                fila = ctk.CTkFrame(self.chips, fg_color="transparent")
                fila.pack(anchor="w", pady=2)
                largo = 0
            ctk.CTkLabel(fila, text=f" {t} ", font=fnt(12), fg_color="#2A2A2A", text_color="#E0E0E0",
                         corner_radius=10, height=26).pack(side="left", padx=(0, 6))
            largo += len(t) + 3

    # ── Portadas ─────────────────────────────────────────────
    def descargar_portada(self, titulo, tipo, anio):
        clave = (titulo.lower(), tipo, anio)
        if clave in self.cache:
            return self.cache[clave]
        img, hubo_error = buscar_portada(titulo, tipo, anio)
        if img is not None or not hubo_error:
            self.cache[clave] = img
        return img

    def pedir_portada(self, titulo, tipo, anio, callback):
        def tarea():
            img = self.descargar_portada(titulo, tipo, anio)
            try:
                self.after(0, lambda: callback(img))
            except Exception:
                pass
        self.pool.submit(tarea)

    # ── Acciones ─────────────────────────────────────────────
    def mostrar_vacio(self, icono, titulo, subtitulo):
        for w in self.lista.winfo_children():
            w.destroy()
        self.tarjetas.clear()
        self.tarjeta_sel = None
        caja = ctk.CTkFrame(self.lista, fg_color="transparent")
        caja.pack(expand=True, pady=130)
        ctk.CTkLabel(caja, text=icono, font=fnt(54)).pack()
        ctk.CTkLabel(caja, text=titulo, font=fnt(18, True), text_color=BLANCO).pack(pady=(8, 2))
        ctk.CTkLabel(caja, text=subtitulo, font=fnt(13), text_color=GRIS).pack()

    def preferencias(self):
        return [
            TIPOS_UI[self.seg_tipo.get()],
            self.mapas["genero"].get(self.selectores["genero"].get(), ""),
            self.mapas["clasif"].get(self.selectores["clasif"].get(), ""),
            self.mapas["anio"].get(self.selectores["anio"].get(), ""),
            self.mapas["pais"].get(self.selectores["pais"].get(), ""),
            self.entrada_actor.get().strip(),
        ]

    def buscar(self):
        self.reset_detalle()
        prefs = self.preferencias()
        total = sum(bool(p) for p in prefs)
        if not total:
            self.estado.configure(text="Selecciona al menos una preferencia.")
            self.mostrar_vacio("🎯", "Falta elegir algo", "Escoge al menos un filtro en el panel izquierdo.")
            return
        resultado = recomendar(self.df, *prefs)
        if resultado.empty:
            self.estado.configure(text="No se encontraron recomendaciones.")
            self.mostrar_vacio("😕", "Sin coincidencias", "Prueba quitando algún filtro.")
            return

        for w in self.lista.winfo_children():
            w.destroy()
        self.tarjetas.clear()
        for _, fila in resultado.iterrows():
            puntos = int(fila["coincidencias"])
            t = Tarjeta(self.lista, self, fila, puntos, total)
            t.pack(fill="x", pady=6, padx=(0, 8))
            self.tarjetas.append(t)
            self.pedir_portada(
                str(fila["title"]), str(fila["type"]), int(fila["release_year"]),
                lambda img, t=t: (img is not None and t.winfo_exists()) and poner_foto(t.poster, img, 64, 92),
            )
        self.estado.configure(text=f"{len(resultado)} recomendaciones  ·  {total} filtros activos  ·  ordenadas por coincidencia")
        self.seleccionar(self.tarjetas[0])

    def seleccionar(self, tarjeta):
        if self.tarjeta_sel is not None and self.tarjeta_sel.winfo_exists():
            self.tarjeta_sel.marcar(False)
        self.tarjeta_sel = tarjeta
        tarjeta.marcar(True)
        self.mostrar_detalle(tarjeta.fila)

    def mostrar_detalle(self, fila):
        titulo = str(fila["title"])
        self.titulo_actual = titulo
        poner_placeholder(self.poster_det, 230, 330, "…", 40)

        def al_llegar(img, t=titulo):
            if t != self.titulo_actual:
                return
            if img is not None:
                poner_foto(self.poster_det, img, 230, 330)
            else:
                poner_placeholder(self.poster_det, 230, 330, "N", 48)
        self.pedir_portada(titulo, str(fila["type"]), int(fila["release_year"]), al_llegar)

        tipo_es = TIPOS.get(fila["type"], fila["type"])
        generos = traducir_lista(fila["genres"], GENEROS).split(", ")
        paises = traducir_lista(fila["country"], PAISES)
        elenco = fila["cast"] if fila["cast"] != "Unknown" else "Desconocido"

        self.lbl_titulo.configure(text=titulo)
        self.badge.configure(text=fila["rating"], fg_color=COLOR_RATING.get(fila["rating"], "#444444"))
        self.badge.pack(side="left", padx=(0, 10), before=self.lbl_meta)
        self.lbl_meta.configure(text=f"{fila['release_year']}  ·  {tipo_es}")
        self.poner_chips(generos)
        sinopsis = fila["description"] if "description" in fila.index and pd.notna(fila["description"]) else "Sin descripción disponible."
        self.lbl_sinopsis.configure(text=sinopsis)
        self.lbl_pais.configure(text=paises)
        self.lbl_elenco.configure(text=elenco)
        self.btn_netflix.configure(state="normal", fg_color=ROJO)

    def abrir_en_netflix(self):
        if self.titulo_actual:
            webbrowser.open(f"https://www.netflix.com/search?q={quote_plus(self.titulo_actual)}")

    def limpiar(self):
        self.seg_tipo.set("Todos")
        for sel in self.selectores.values():
            sel.set(CUALQUIERA)
        self.entrada_actor.delete(0, "end")
        self.reset_detalle()
        self.estado.configure(text="Selecciona tus preferencias para comenzar.")
        self.mostrar_vacio("🍿", "Elige tus gustos y pulsa Buscar",
                           "Puedes combinar tipo, género, país, año o actor.")

    def cerrar(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.destroy()


def iniciar():
    try:
        df = cargar_datos()
    except Exception as error:
        messagebox.showerror("Error al cargar los datos",
                             f"Coloca NetFlix.csv junto al archivo .py.\n\n{error}")
        return
    App(df).mainloop()


if __name__ == "__main__":
    iniciar()
