"""All plots accept the same filtered hourly table."""
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from filters import WEEK, SEASONS

INK, TEAL, GOLD, BLUE = "#173650", "#008675", "#E9A044", "#4882BD"
PALETTE = [BLUE, TEAL, GOLD, INK]
TITLES = ["Daily rentals", "Rentals by hour of day", "Cumulative rentals",
          "Share of rentals by season", "Hourly rental distribution",
          "Hourly rentals by season", "Temperature and rentals",
          "Feature correlations", "Hours by weather condition", "Rentals by time of day"]


def plot(i, d):
    fig, ax = plt.subplots(figsize=(6.4, 4.35), layout="constrained")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, colors=INK, labelsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e4ebee")
    if i in (0, 2):
        s = d.groupby("Date").Rentals.sum()
        if i == 0:
            s = s.asfreq("D")
            ax.plot(s.index, s, color=TEAL, lw=1.6, marker=".", ms=4)
        else:
            s = s.cumsum()
            ax.fill_between(s.index, s.values, step="post", color="#bce8df")
            ax.step(s.index, s, where="post", color=TEAL, lw=2, marker=".", ms=3)
        if len(s) == 1:
            ax.set_xticks(s.index)
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
        else:
            loc = mdates.AutoDateLocator(minticks=3, maxticks=6)
            ax.xaxis.set_major_locator(loc)
            ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))
        ax.set(xlabel="Date", ylabel="Rentals" if i == 0 else "Running total")
        ax.yaxis.set_major_formatter("{x:,.0f}")
    elif i == 1:
        s = d.groupby("Hour").Rentals.mean()
        ax.bar(s.index, s, color=np.where(s.eq(s.max()), GOLD, TEAL))
        ax.set(xticks=range(0, 24, 3), xlim=(-.8, 23.8), xlabel="Hour in Seoul (00–23)",
               ylabel="Mean rentals per hour")
    elif i == 3:
        s = d.groupby("Season").Rentals.sum().reindex(SEASONS).dropna()
        s = s[s > 0]
        if len(s):
            parts = ax.pie(s, colors=[PALETTE[SEASONS.index(k)] for k in s.index],
                           wedgeprops=dict(edgecolor="white", width=.56))[0]
            ax.legend(parts, [f"{k}   {v/s.sum():.1%}" for k, v in s.items()],
                      loc="center left", bbox_to_anchor=(.98, .5), frameon=False)
        else:
            ax.axis("off")
            ax.text(.5, .5, "No rentals to divide", ha="center")
    elif i == 4:
        sns.histplot(data=d, x="Rentals", bins=min(28, d.Rentals.nunique()),
                     color=TEAL, ax=ax)
        ax.set(xlabel="Rentals in one hour", ylabel="Number of hours")
    elif i in (5, 9):
        key = "Season" if i == 5 else "Period"
        levels = SEASONS if i == 5 else list(d.Period.cat.categories)
        order = [k for k in levels if k in set(d[key])]
        if i == 5:
            sns.boxplot(data=d, x=key, y="Rentals", color="#7ed4c4", order=order,
                        fliersize=2, linewidth=1.3, ax=ax)
        else:
            sns.violinplot(data=d, x=key, y="Rentals", color="#7ed4c4", order=order,
                           cut=0, inner="quart", linewidth=1, ax=ax)
        ax.set(xlabel=key, ylabel="Rentals per hour")
    elif i == 6:
        ax.scatter(d.Temp, d.Rentals, s=13, alpha=.32, color=TEAL, linewidths=0)
        ax.set(xlabel="Temperature (°C)", ylabel="Rentals per hour")
    elif i == 7:
        cols = ["Rentals", "Temp", "Humidity", "Wind", "Rain", "Sun"]
        if len(d) < 2 or d[cols].nunique().max() < 2:
            ax.axis("off")
            ax.text(.5, .5, "Correlation needs variation", ha="center")
        else:
            sns.heatmap(d[cols].corr(), cmap=sns.diverging_palette(25, 175, as_cmap=True),
                        annot=True, fmt=".2f", vmin=-1, vmax=1, cbar=False, ax=ax)
            ax.tick_params(axis="x", rotation=30)
            ax.tick_params(axis="y", rotation=0)
    else:
        sns.countplot(data=d, x="Weather", order=["Dry", "Rain", "Snow"],
                      color=BLUE, ax=ax)
        ax.bar_label(ax.containers[0], padding=3)
        ax.margins(y=.15)
        ax.set(xlabel="Recorded condition", ylabel="Number of hours")
    ax.set_title(TITLES[i], loc="left", color=INK, weight="bold", fontsize=16, pad=18)
    ax.xaxis.label.set_size(12)
    ax.yaxis.label.set_size(12)
    return fig
