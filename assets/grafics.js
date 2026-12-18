"use strict";

if (window.Plotly) {
  for (const spec of document.querySelectorAll(".dades-grafic")) {
    const chart = spec.previousElementSibling;
    const { data, layout } = JSON.parse(spec.textContent);
    const axis = {
      automargin: true,
      fixedrange: true,
      gridcolor: "#e5e9e1",
      zerolinecolor: "#c5d0c5",
    };

    chart.hidden = false;
    Plotly.newPlot(chart, data, {
      autosize: true,
      font: { family: "system-ui, sans-serif", size: 12, color: "#24483d" },
      hoverlabel: { bgcolor: "#17362f", font: { color: "#fffefa" }, align: "left" },
      margin: { t: layout.annotations ? 54 : 26, r: 12, b: 88, l: 70 },
      paper_bgcolor: "transparent",
      plot_bgcolor: "transparent",
      separators: ",.",
      ...layout,
      legend: {
        orientation: "h", yanchor: "bottom", y: -0.46, x: 0,
        itemclick: false, itemdoubleclick: false, ...layout.legend,
      },
      xaxis: { ...axis, showgrid: false, ...layout.xaxis },
      yaxis: { ...axis, rangemode: "tozero", ...layout.yaxis },
    }, { displayModeBar: false, responsive: true, scrollZoom: false }).catch(() => {
      chart.hidden = true;
    });
  }
}
