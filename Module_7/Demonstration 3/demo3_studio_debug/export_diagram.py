from triage_graph import graph


def main():
    mermaid = graph.get_graph().draw_mermaid()
    print(mermaid)
    with open("graph.mmd", "w", encoding="utf-8") as f:
        f.write(mermaid)
    print("\nWrote graph.mmd (paste into any Mermaid viewer).")

    try:
        png = graph.get_graph().draw_mermaid_png()
        with open("graph.png", "wb") as f:
            f.write(png)
        print("Wrote graph.png")
    except Exception as exc:  # noqa: BLE001
        print(f"(Skipped PNG -- draw_mermaid_png needs network to mermaid.ink: {exc})")


if __name__ == "__main__":
    main()
