
"""
PHASE 5: INTERACTIVE STORY GENERATOR
Electricity Consumption Analysis - India (2019-2020)

Generates a 5-scene interactive HTML story using Plotly.
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path


class StoryGenerator:
    """Generate multi-scene HTML story from electricity dataset"""

    def __init__(self, df: pd.DataFrame, output_dir: str):
        self.df = df
        self.output_dir = Path(output_dir)
        self.scenes = []

    def scene_1_big_picture(self):
        print("Creating Scene 1: Big Picture")

        yearly = self.df.groupby("Year")["Usage"].sum()

        fig_year = go.Figure(
            data=[go.Bar(x=yearly.index, y=yearly.values)]
        )
        fig_year.update_layout(title="Total Consumption by Year")

        regional = (
            self.df.groupby("Region_Full")["Usage"]
            .sum()
            .sort_values(ascending=False)
        )

        fig_region = px.bar(
            x=regional.index,
            y=regional.values,
            title="Regional Consumption"
        )

        html = f"""
        <h2>Scene 1: Big Picture</h2>
        {fig_year.to_html(include_plotlyjs=False)}
        {fig_region.to_html(include_plotlyjs=False)}
        """

        self.scenes.append(("Scene1", html))

    def scene_2_regional_variations(self):
        print("Creating Scene 2: Regional Variations")

        regional = (
            self.df.groupby("Regions")["Usage"]
            .sum()
            .sort_values(ascending=False)
        )

        fig = px.bar(
            x=regional.index,
            y=regional.values,
            title="Consumption by Region"
        )

        html = f"""
        <h2>Scene 2: Regional Variations</h2>
        {fig.to_html(include_plotlyjs=False)}
        """

        self.scenes.append(("Scene2", html))

    def scene_3_lockdown_impact(self):
        print("Creating Scene 3: Lockdown Impact")

        stats = self.df.groupby("Period")["Usage"].mean()

        fig = px.bar(
            x=stats.index,
            y=stats.values,
            title="Average Consumption by Period"
        )

        html = f"""
        <h2>Scene 3: Lockdown Impact</h2>
        {fig.to_html(include_plotlyjs=False)}
        """

        self.scenes.append(("Scene3", html))

    def scene_4_recovery(self):
        print("Creating Scene 4: Recovery")

        state_avg = (
            self.df.groupby(["States", "Period"])["Usage"]
            .mean()
            .reset_index()
        )

        before = state_avg[state_avg["Period"] == "Before Lockdown"].set_index("States")["Usage"]
        during = state_avg[state_avg["Period"] == "During Lockdown"].set_index("States")["Usage"]
        after = state_avg[state_avg["Period"] == "After Lockdown"].set_index("States")["Usage"]

        recovery = ((after - during) / during * 100).dropna()

        fig = px.bar(
            x=recovery.head(10).values,
            y=recovery.head(10).index,
            orientation="h",
            title="Top Recovery States"
        )

        html = f"""
        <h2>Scene 4: Recovery</h2>
        {fig.to_html(include_plotlyjs=False)}
        """

        self.scenes.append(("Scene4", html))

    def scene_5_conclusions(self):
        print("Creating Scene 5: Conclusions")

        top_states = (
            self.df.groupby("States")["Usage"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        fig = px.bar(
            x=top_states.values,
            y=top_states.index,
            orientation="h",
            title="Top Consuming States"
        )

        html = f"""
        <h2>Scene 5: Conclusions</h2>
        {fig.to_html(include_plotlyjs=False)}
        """

        self.scenes.append(("Scene5", html))

    def generate_story_html(self):

        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_file = self.output_dir / "electricity_story.html"

        html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Electricity Story</title>
<script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
</head>
<body>
<h1>Electricity Consumption Story</h1>
"""

        for _, content in self.scenes:
            html += f'<div style="margin-bottom:40px">{content}</div>'

        html += "</body></html>"

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(html)

        print("Story saved to:", output_file)


def main():

    df = pd.read_csv("electricity_consumption_enhanced.csv")
    df["Dates"] = pd.to_datetime(df["Dates"])

    story = StoryGenerator(df, "story_output")

    story.scene_1_big_picture()
    story.scene_2_regional_variations()
    story.scene_3_lockdown_impact()
    story.scene_4_recovery()
    story.scene_5_conclusions()

    story.generate_story_html()


if __name__ == "__main__":
    main()
