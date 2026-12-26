import os
import sys
from pathlib import Path
from typing import Optional, List

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
from InquirerPy import inquirer

from subfetch import __version__
from subfetch.core.parser import parse_video, is_video_file, VIDEO_EXTENSIONS
from subfetch.core.models import VideoInfo, SubtitleCandidate
from subfetch.core.downloader import SubtitleManager


# Configure UTF-8 encoding for Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

app = typer.Typer(
    name="subfetch",
    help="Smart multi-language CLI tool for downloading synchronized subtitles.",
    add_completion=False,
)
console = Console(safe_box=True)


def version_callback(value: bool):
    if value:
        console.print(f"[bold cyan]subfetch[/bold cyan] version [green]{__version__}[/green]")
        raise typer.Exit()


@app.callback()
def main_callback(
    version: Optional[bool] = typer.Option(
        None, "-v", "--version", callback=version_callback, is_eager=True, help="Show version information."
    ),
):
    """Smart multi-language CLI tool for downloading synchronized subtitles."""
    pass


def format_candidate_label(c: SubtitleCandidate) -> str:
    episode_info = ""
    if c.season is not None and c.episode is not None:
        episode_info = f"S{c.season:02d}E{c.episode:02d} | "

    translator = f"Translator: {c.translator}" if c.translator else ""
    fps = f"{c.fps} FPS" if c.fps else ""
    downloads = f"{c.downloads:,} downloads" if c.downloads else ""
    rip = f"[{c.release_info[:40]}...]" if len(c.release_info) > 40 else f"[{c.release_info}]"

    if c.provider == "embedded":
        prov_tag = "[Embedded]"
    elif c.provider == "turkcealtyazi":
        prov_tag = "[TurkceAltyazi]"
    elif c.provider in ["subliminal", "opensubtitles"]:
        sub_prov = str(c.extra_data.get("sub_provider", "")).lower()
        if "bsplayer" in sub_prov:
            prov_tag = "[BSPlayer]"
        elif "podnapisi" in sub_prov:
            prov_tag = "[Podnapisi]"
        else:
            prov_tag = "[OpenSubtitles]"
    else:
        prov_tag = f"[{c.provider}]"

    sync_badge = " [bold green]★ HASH[/bold green]" if c.hash_matched else ""

    meta_parts = [p for p in [prov_tag, episode_info, translator, fps, downloads] if p]
    meta_str = " | ".join(meta_parts)
    return f"({c.score:.0f}p{sync_badge}) {meta_str} {rip}"


def process_single_video(
    manager: SubtitleManager,
    video: VideoInfo,
    auto: bool = False,
    force: bool = False,
    no_suffix: bool = False,
    lang: str = "en",
) -> bool:
    console.print()
    meta_lines = [
        f"[bold white]Title:[/bold white] [cyan]{video.title}[/cyan]",
    ]
    if video.imdb_id:
        meta_lines.append(f"[bold white]IMDb ID:[/bold white] [magenta]{video.imdb_id}[/magenta]")
    if video.is_tv:
        meta_lines.append(
            f"[bold white]Episode:[/bold white] [yellow]Season {video.season}, Episode {video.episode}[/yellow]"
        )
    if video.year:
        meta_lines.append(f"[bold white]Year:[/bold white] [magenta]{video.year}[/magenta]")
    if video.release_group:
        meta_lines.append(f"[bold white]Release:[/bold white] [green]{video.release_group}[/green]")
    if video.screen_size:
        meta_lines.append(f"[bold white]Resolution:[/bold white] {video.screen_size}")
    if video.source:
        meta_lines.append(f"[bold white]Source:[/bold white] {video.source}")
    if video.fps:
        meta_lines.append(f"[bold white]FPS (Stream):[/bold white] [blue]{video.fps}[/blue]")

    console.print(
        Panel(
            "\n".join(meta_lines),
            title=f"[bold cyan]> {video.display_name}[/bold cyan]",
            border_style="cyan",
            box=box.ROUNDED,
        )
    )

    # Check if subtitle already exists
    if video.path:
        suffixes_to_check = (
            [".srt", ".ass", ".vtt"]
            if no_suffix
            else [f".{lang}.srt", f".{lang}.ass", f".{lang}.vtt", ".srt"]
        )
        existing_sub = None
        for sfx in suffixes_to_check:
            cand = video.path.with_suffix(sfx)
            if cand.exists():
                existing_sub = cand
                break
        if existing_sub and not force:
            console.print(
                f"[yellow][i] Subtitle file already exists:[/yellow] [dim]{existing_sub.name}[/dim] (Skipped; use --force to re-download)"
            )
            return True

    providers_label = (
        "Embedded + TurkceAltyazi + OpenSubtitles + BSPlayer + Podnapisi"
        if lang in ("tr", "en")
        else "Embedded + OpenSubtitles + BSPlayer + Podnapisi"
    )
    with console.status(
        f"[bold green]Searching for {lang.upper()} subtitles ({providers_label})...[/bold green]",
        spinner="dots",
    ):
        candidates = manager.find_subtitles(video, lang=lang)

    if not candidates:
        console.print(f"[red][X] No matching {lang.upper()} subtitles found.[/red]")
        return False

    console.print(f"[green][V] Found {len(candidates)} subtitle(s).[/green]")

    selected_candidate: Optional[SubtitleCandidate] = None

    if auto or len(candidates) == 1:
        selected_candidate = candidates[0]
        console.print(f"[cyan][*] Auto-selected best match:[/cyan] [bold]{selected_candidate.release_info or selected_candidate.title}[/bold] ([yellow]{selected_candidate.score:.0f}p[/yellow])")
    else:
        # Show table of top candidates
        table = Table(box=box.SIMPLE_HEAVY, show_header=True, header_style="bold cyan")
        table.add_column("#", style="dim", width=4)
        table.add_column("Score", justify="right", style="yellow")
        table.add_column("Provider", style="cyan")
        if video.is_tv:
            table.add_column("Episode", style="magenta")
        table.add_column("Translator / Type", style="green")
        table.add_column("FPS", style="blue")
        table.add_column("Downloads", justify="right")
        table.add_column("Matching Releases (Rip)", style="white")

        for idx, c in enumerate(candidates[:12], start=1):
            score_display = f"{c.score:.0f} ★" if c.hash_matched else f"{c.score:.0f}"
            if c.provider == "embedded":
                prov_display = "Embedded"
            elif c.provider == "turkcealtyazi":
                prov_display = "TurkceAltyazi"
            elif c.provider in ["subliminal", "opensubtitles"]:
                sub_prov = str(c.extra_data.get("sub_provider", "")).lower()
                if "bsplayer" in sub_prov:
                    prov_display = "BSPlayer"
                elif "podnapisi" in sub_prov:
                    prov_display = "Podnapisi"
                else:
                    prov_display = "OpenSubtitles"
            else:
                prov_display = c.provider
            row_items = [str(idx), score_display, prov_display]
            if video.is_tv:
                ep_str = f"S{c.season:02d}E{c.episode:02d}" if c.season and c.episode else "-"
                row_items.append(ep_str)
            row_items.extend([
                c.translator or "-",
                c.fps or "-",
                f"{c.downloads:,}" if c.downloads else "-",
                (c.release_info[:45] + "...") if len(c.release_info) > 45 else (c.release_info or "-")
            ])
            table.add_row(*row_items)

        console.print(table)

        # Interactive selector (use indices to avoid InquirerPy's asdict() corrupting SubtitleCandidate)
        choices = [
            {"name": format_candidate_label(c), "value": idx}
            for idx, c in enumerate(candidates[:15])
        ]
        choices.append({"name": "[Cancel / Skip]", "value": None})

        try:
            selected_idx = inquirer.select(
                message="Select a subtitle to download:",
                choices=choices,
                default=0
            ).execute()
        except KeyboardInterrupt:
            console.print("\n[yellow]Operation cancelled.[/yellow]")
            return False

        if selected_idx is None:
            console.print("[yellow]Download skipped.[/yellow]")
            return False

        selected_candidate = candidates[selected_idx]

    with console.status("[bold cyan]Downloading subtitle and converting to UTF-8...[/bold cyan]", spinner="dots"):
        res = manager.download_and_save(
            candidate=selected_candidate,
            video=video,
            add_language_suffix=not no_suffix,
            lang=lang,
        )

    if res.success and res.subtitle_path:
        console.print(f"[bold green][V] Subtitle saved:[/bold green] [underline white]{res.subtitle_path}[/underline white]")
        return True
    else:
        console.print(f"[bold red][X] Error:[/bold red] {res.message}")
        return False


@app.command(name="download", help="Download synchronized subtitles for a video file, directory, or title query.")
def download(
    target: str = typer.Argument(".", help="Video file path, directory, or search query (default: current directory '.')."),
    lang: str = typer.Option("en", "-l", "--lang", help="Target subtitle language code (e.g. en, tr, de, fr, es). Default: en."),
    auto: bool = typer.Option(False, "-a", "--auto", help="Automatically download the highest-scoring subtitle without prompting."),
    force: bool = typer.Option(False, "-f", "--force", help="Overwrite existing subtitle files."),
    recursive: bool = typer.Option(False, "-r", "--recursive", help="Scan subdirectories recursively when a directory is given."),
    no_suffix: bool = typer.Option(False, "--no-suffix", help="Save directly as '.srt' instead of '.<lang>.srt'"),
    version: Optional[bool] = typer.Option(None, "-v", "--version", callback=version_callback, is_eager=True),
):
    lang_code = lang.strip().lower() or "en"
    target_path = Path(target)
    manager = SubtitleManager()

    # Case 1: Directory scan
    if target_path.exists() and target_path.is_dir():
        pattern = "**/*" if recursive else "*"
        video_files: List[Path] = [
            f for f in target_path.glob(pattern)
            if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS
        ]

        if not video_files:
            console.print(f"[yellow]No video files found in directory:[/yellow] {target_path}")
            raise typer.Exit()

        console.print(f"[bold cyan]Found {len(video_files)} video file(s).[/bold cyan]")
        success_count = 0
        try:
            for vfile in video_files:
                v_info = parse_video(vfile)
                ok = process_single_video(manager, v_info, auto=auto, force=force, no_suffix=no_suffix, lang=lang_code)
                if ok:
                    success_count += 1
        except KeyboardInterrupt:
            console.print("\n[yellow]Batch download cancelled.[/yellow]")

        console.print()
        console.print(f"[bold green]Done:[/bold green] Downloaded subtitles for {success_count}/{len(video_files)} video(s).")
        return

    # Case 2: Single existing video file
    if target_path.exists() and target_path.is_file():
        v_info = parse_video(target_path)
        process_single_video(manager, v_info, auto=auto, force=force, no_suffix=no_suffix, lang=lang_code)
        return

    # Case 3: Title query string (e.g. "Severance S02E01" or "Inception 2010")
    v_info = parse_video(target)
    process_single_video(manager, v_info, auto=auto, force=force, no_suffix=no_suffix, lang=lang_code)


def main():
    # Allow running directly: "subfetch ." or "subfetch -a ." without typing "download"
    if len(sys.argv) == 1:
        sys.argv.insert(1, "download")
    elif len(sys.argv) > 1 and sys.argv[1] not in ("download", "--help", "-h", "--version", "-v"):
        sys.argv.insert(1, "download")
    app()


if __name__ == "__main__":
    main()
