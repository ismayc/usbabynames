"""Draws the README figures of the name Chester, with plotnine and plotly.

Run from the repository root, with the "plots" dependency group installed:
    python python/readme_plots.py [folder for an interactive plotly page]
"""

import sys
from pathlib import Path

import plotly.graph_objects as go
import plotnine as p9
import polars as pl
from plotly.subplots import make_subplots

from usbabynames import babynames

FIGURES = Path(__file__).resolve().parent / "figures"
TITLE = "Chester peaked around 1920 and has edged up since 2021"
SOURCE = "Source: Social Security Administration, via usbabynames."
LIMIT = "Early years cover only part of births."
PANELS = ["Boys named Chester", "Per 100,000 boys with a Social Security record"]
BLUE, ORANGE = "#1f5f8b", "#c8501e"

# One row for each year and panel.
chester = (
    babynames.filter(name="Chester", sex="M")
    .select("year", pl.col("n").cast(pl.Float64).alias(PANELS[0]),
            (pl.col("prop") * 1e5).alias(PANELS[1]))
    .unpivot(index="year", variable_name="panel")
    .with_columns(pl.col("panel").cast(pl.Enum(PANELS)))
)
# The points to label: the peak of each panel, and the last year.
is_peak = pl.col("value") == pl.col("value").max().over("panel")
is_last = pl.col("year") == pl.col("year").max()
points = chester.with_columns(
    label_y=pl.col("value") + 0.05 * pl.col("value").max().over("panel")
).filter(is_peak | is_last).with_columns(
    label=pl.format("{}: {}", "year", pl.col("value").map_elements(
        lambda v: f"{v:,.0f}", return_dtype=pl.String))
)


def plotnine_figure():
    def text(rows, ha):
        return p9.geom_text(p9.aes(y="label_y", label="label"), data=rows, ha=ha,
                            va="bottom", size=11)

    return (
        p9.ggplot(chester, p9.aes("year", "value"))
        + p9.geom_line(color=BLUE, size=0.9)
        + p9.geom_point(data=points, color=ORANGE, size=2.4)
        + text(points.filter(~is_last), "center")
        + text(points.filter(is_last), "right")
        + p9.facet_wrap("panel", ncol=1, scales="free_y")
        + p9.scale_x_continuous(breaks=range(1880, 2021, 20))
        + p9.scale_y_continuous(labels=lambda ys: [f"{y:,.0f}" for y in ys],
                                limits=(0, None), expand=(0.02, 0, 0.12, 0))
        + p9.labs(title=TITLE, x="Year of birth", y="", caption=f"{SOURCE} {LIMIT}")
        + p9.theme_minimal(base_size=12)
        + p9.theme(
            figure_size=(8, 6.5),
            panel_grid_minor=p9.element_blank(),
            plot_title_position="plot",
            plot_title=p9.element_text(ha="left", margin={"b": 12, "units": "pt"}),
            strip_text=p9.element_text(ha="left", weight="bold"),
            plot_caption=p9.element_text(color="#666666", size=9),
        )
    )


def plotly_figure():
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.12,
                        subplot_titles=[f"<b>{p}</b>" for p in PANELS])
    # Text starts at the left edge, so that it fits on a phone.
    fig.update_annotations(x=0, xanchor="left", xshift=-45, font_size=12)
    for row, panel in enumerate(PANELS, start=1):
        line = chester.filter(pl.col("panel") == panel)
        dots = points.filter(pl.col("panel") == panel)
        fig.add_scatter(x=line["year"], y=line["value"], mode="lines",
                        line=dict(color=BLUE, width=2.5, simplify=False), row=row, col=1,
                        hovertemplate="%{x}: %{y:,.0f}<extra></extra>")
        fig.add_scatter(x=dots["year"], y=dots["value"], text=dots["label"],
                        mode="markers+text", hoverinfo="skip", cliponaxis=False,
                        marker=dict(color=ORANGE, size=9),
                        textposition=["top center", "top left"],
                        textfont=dict(color="black", size=13), row=row, col=1)
        fig.update_yaxes(range=[0, line["value"].max() * 1.2], tickformat=",",
                         row=row, col=1)
    fig.update_xaxes(tick0=1880, dtick=20, range=[1876, 2029], tickangle=0,
                     showticklabels=True, ticklabelstandoff=8)
    fig.update_xaxes(title_text="Year of birth", row=2, col=1)
    fig.add_annotation(text=f"{SOURCE}<br>{LIMIT}", x=0, y=0, xshift=-45, yshift=-60,
                       xref="paper", yref="paper", xanchor="left", yanchor="top",
                       align="left", showarrow=False, font=dict(size=11, color="#666666"))
    fig.update_layout(template="plotly_white", showlegend=False, height=650,
                      title=dict(text=TITLE.replace(" and ", "<br>and "), x=0, xref="container",
                                 pad_l=10),
                      margin=dict(l=55, r=20, t=100, b=110))
    return fig


if __name__ == "__main__":
    FIGURES.mkdir(exist_ok=True)
    plotnine_figure().save(FIGURES / "chester-plotnine.png", dpi=150, verbose=False)
    fig = plotly_figure()
    fig.write_image(FIGURES / "chester-plotly.png", width=800, height=650, scale=1.5)
    if len(sys.argv) > 1:
        fig.write_html(Path(sys.argv[1]) / "chester-plotly.html",
                       config={"responsive": True})
