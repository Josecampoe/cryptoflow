"""Entry point for the CryptoFlow DEX application."""

import flet as ft
from src.engine.matching_engine import MatchingEngine
from src.simulation.simulator import Simulator
from ui.app import CryptoFlowApp


def main() -> None:
    """Bootstrap the engine, run the simulation, and launch the Flet app."""
    engine = MatchingEngine()
    Simulator(engine).run()
    app = CryptoFlowApp(engine)
    ft.app(target=app.build)


if __name__ == "__main__":
    main()
