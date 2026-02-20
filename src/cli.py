import click
from pathlib import Path
from typing import Optional

from .core import DoggieCodec


@click.group()
def main() -> None:
	pass

@main.command()
@click.argument("input_file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument("output_image", type=click.Path(dir_okay=False, path_type=Path))
def encode(input_file: Path, output_image: Path) -> None:
	DoggieCodec.encode(input_file, output_image)
	click.echo(f"Encoded: {input_file} -> {output_image}")


@main.command()
@click.argument("input_image", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument("output", required=False, type=click.Path(path_type=Path))
def decode(input_image: Path, output: Optional[Path]) -> None:
	target = DoggieCodec.decode(input_image, output)
	click.echo(f"Decoded: {input_image} -> {target}")


if __name__ == "__main__":
	main()
