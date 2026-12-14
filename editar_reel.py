#!/usr/bin/env python3
"""Edição de reels dos achadinhos @transformandocomashopee.

A geração do clipe UGC acontece fora (Muse); aqui só a edição:
junta clipes, moldura rosa/lilás, gancho, preço datado, CTA com
palavra-chave, piano de fundo + ruídos naturais sutis.
Velocidade normal, sem câmera lenta. Saída 1080x1920 H.264+AAC.
"""
import argparse, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
ROSA = (236, 72, 153)
LILAS = (168, 85, 247)
BRANCO = (255, 255, 255)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]

def font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def overlay(gancho, preco, data_preco, palavra):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # moldura rosa/lilás
    for i in range(14):
        c = ROSA if i < 7 else LILAS
        d.rectangle([i, i, W - 1 - i, H - 1 - i], outline=c + (255,))
    # gancho no topo (área segura)
    f = font(64)
    linhas, atual = [], ""
    for w in gancho.upper().split():
        if d.textlength((atual + " " + w).strip(), font=f) > W - 220 and atual:
            linhas.append(atual); atual = w
        else:
            atual = (atual + " " + w).strip()
    if atual: linhas.append(atual)
    th = 84 * len(linhas) + 36
    d.rounded_rectangle([60, 110, W - 60, 110 + th], 36, fill=LILAS + (225,))
    y = 128
    for ln in linhas:
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill=BRANCO + (255,))
        y += 84
    # selo de preço
    fp, fd = font(72), font(34)
    txt = preco
    tw = d.textlength(txt, font=fp)
    d.rounded_rectangle([60, H - 560, 110 + tw, H - 400], 32, fill=ROSA + (235,))
    d.text((85, H - 545), txt, font=fp, fill=BRANCO + (255,))
    d.text((85, H - 458), f"*preço de {data_preco}, pode mudar", font=fd, fill=BRANCO + (255,))
    # CTA palavra-chave (acima da UI do Instagram)
    fc = font(54)
    cta = f"Comenta {palavra.upper()}"
    sub = "que te mando o link no Direct"
    d.rounded_rectangle([60, H - 380, W - 170, H - 230], 32, fill=(40, 20, 60, 215))
    d.text((95, H - 362), cta, font=fc, fill=BRANCO + (255,))
    d.text((95, H - 292), sub, font=font(40), fill=(240, 220, 255, 255))
    # handle + publi
    fh = font(38)
    d.text((60, H - 200), "@transformandocomashopee", font=fh, fill=BRANCO + (255,),
           stroke_width=2, stroke_fill=(60, 20, 80, 255))
    d.text((W - 210, 110 + th + 18), "#publi", font=fh, fill=BRANCO + (255,),
           stroke_width=2, stroke_fill=(60, 20, 80, 255))
    return img

def run(cmd):
    print("+", " ".join(cmd[:6]), "...", flush=True)
    subprocess.run(cmd, check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clipes", nargs="+", required=True)
    ap.add_argument("--gancho", required=True)
    ap.add_argument("--preco", required=True)
    ap.add_argument("--data-preco", required=True)
    ap.add_argument("--palavra", required=True)
    ap.add_argument("--musica", default="")
    ap.add_argument("--hold-at", type=float, default=0,
                    help="segundo do vídeo junto onde inserir a espera (produto parado esquentando)")
    ap.add_argument("--hold-seconds", type=float, default=0,
                    help="duração da espera em velocidade normal (repete o trecho de 1s anterior ao ponto)")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()

    with tempfile.TemporaryDirectory() as td:
        ov = os.path.join(td, "overlay.png")
        overlay(a.gancho, a.preco, a.data_preco, a.palavra).save(ov)
        # normaliza e junta clipes (velocidade normal)
        partes = []
        for i, c in enumerate(a.clipes):
            p = os.path.join(td, f"parte{i}.mp4")
            run(["ffmpeg", "-y", "-v", "error", "-i", c,
                 "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-ar", "48000", "-ac", "2", p])
            partes.append(p)
        lista = os.path.join(td, "lista.txt")
        open(lista, "w").write("".join(f"file '{p}'\n" for p in partes))
        junto = os.path.join(td, "junto.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
             "-i", lista, "-c", "copy", junto])
        if a.hold_seconds > 0 and a.hold_at > 1:
            # espera em velocidade NORMAL: repete o trecho de 1s que
            # antecede o ponto (produto parado na base, vapor/ruídos
            # vivos), sem câmera lenta e sem congelar o quadro.
            segs = []
            def trecho(nome, ini, fim):
                p = os.path.join(td, nome)
                run(["ffmpeg", "-y", "-v", "error", "-i", junto,
                     "-ss", str(ini), "-to", str(fim),
                     "-c:v", "libx264", "-pix_fmt", "yuv420p",
                     "-c:a", "aac", "-ar", "48000", "-ac", "2", p])
                return p
            antes = trecho("antes.mp4", 0, a.hold_at)
            espera = trecho("espera.mp4", a.hold_at - 1, a.hold_at)
            depois = trecho("depois.mp4", a.hold_at, 9999)
            reps = max(1, round(a.hold_seconds))
            lista2 = os.path.join(td, "lista2.txt")
            open(lista2, "w").write(
                f"file '{antes}'\n" + f"file '{espera}'\n" * reps +
                f"file '{depois}'\n")
            junto2 = os.path.join(td, "junto2.mp4")
            run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                 "-i", lista2, "-c", "copy", junto2])
            junto = junto2
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", junto]))
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", junto, "-i", ov]
        if a.musica:
            cmd += ["-i", a.musica]
            fc = (f"[0:v][1:v]overlay=0:0[v];"
                  f"[0:a]volume=0.35,lowpass=f=6000[amb];"
                  f"[2:a]atrim=0:{dur},afade=t=in:st=0:d=1,"
                  f"afade=t=out:st={max(dur-1.5,0)}:d=1.5,volume=0.45[piano];"
                  f"[amb][piano]amix=inputs=2:duration=first:dropout_transition=0[a]")
        else:
            fc = "[0:v][1:v]overlay=0:0[v];[0:a]volume=0.6[a]"
        cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-movflags", "+faststart", a.saida]
        run(cmd)
    print("OK", a.saida)

if __name__ == "__main__":
    main()
