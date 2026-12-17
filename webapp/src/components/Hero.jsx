import { useState } from "react";
import { curriculumData } from "../lib/constants";
import series from "../lib/sampleCloses.json";
import "./notebook.css";

// Closing prices rounded to cents from data/sample_stock_prices.csv, Sep–Oct 2024.
export default function Hero() {
  const [ticker, select] = useState(Object.keys(series)[0]);
  const data = series[ticker];
  const [position, setPosition] = useState(data.length - 1);
  const prices = data.map(([, close]) => close);
  const lo = Math.floor(Math.min(...prices)),
    hi = Math.ceil(Math.max(...prices));
  const x = (i) => (i * 500) / (prices.length - 1),
    y = (p) => 12 + (186 * (hi - p)) / (hi - lo || 1);
  const points = prices.map((p, i) => x(i) + "," + y(p)).join(" ");
  const change = (prices[position] / prices[0] - 1) * 100;
  return (
    <section id="home" className="quant">
      <div className="spread">
        <div>
          <small>Alpha Quant Academy &nbsp; / &nbsp; Python lab</small>
          <h1>
            Quantitative finance, <i>in practice.</i>
          </h1>
          <p>
            Start with a price series. Calculate returns, compare strategies and
            test your assumptions in a Jupyter notebook.
          </p>
          <div className="launch">
            <a href="#curriculum">View curriculum ↓</a>
            <a
              href="https://mybinder.org/v2/gh/mangeshraut712/alpha-quant-academy/main?urlpath=lab"
              target="_blank"
              rel="noreferrer"
            >
              Open Binder ↗
            </a>
          </div>
          <div className="index">
            {curriculumData.tracks.length} tracks &nbsp; / &nbsp;{" "}
            {curriculumData.tracks.flatMap((t) => t.modules).length} lessons
            &nbsp; / &nbsp; <a href="#analyst">Try AI analyst</a>
          </div>
        </div>
        <figure>
          <div className="tickers">
            <small>01 / Sample prices</small>
            <div>
              {Object.keys(series).map((t) => (
                <button
                  type="button"
                  key={t}
                  aria-pressed={t === ticker}
                  onClick={() => {
                    select(t);
                    setPosition(series[t].length - 1);
                  }}
                >
                  {t}
                </button>
              ))}
            </div>
          </div>
          <output aria-live="polite">
            <strong>{prices[position].toFixed(2)}</strong>{" "}
            <span>
              {change > 0 ? "+" : ""}
              {change.toFixed(2)}% since start
            </span>
          </output>
          <svg
            viewBox="0 0 500 216"
            role="img"
            aria-label={
              ticker + " sample closing prices, between " + lo + " and " + hi
            }
          >
            {[12, 58, 105, 151, 198].map((y) => (
              <path d={"M0 " + y + "H500"} stroke="#325449" key={y} />
            ))}
            <polyline
              fill="none"
              stroke="#c2ec79"
              strokeWidth="2.8"
              points={points}
            />
            <path
              d={"M" + x(position) + " 0v210"}
              stroke="#c2ec79"
              strokeDasharray="4 4"
            />
            <circle
              cx={x(position)}
              cy={y(prices[position])}
              r="6"
              fill="#fff"
            />
          </svg>
          <input
            type="range"
            aria-label="Sample trading day"
            aria-valuetext={data[position][0]}
            min="0"
            max={prices.length - 1}
            value={position}
            onChange={(e) => setPosition(Number(e.target.value))}
          />
          <figcaption>
            <span>{data[position][0]}</span>{" "}
            <a href="https://github.com/mangeshraut712/alpha-quant-academy/blob/main/data/sample_stock_prices.csv">
              Sample CSV ↗
            </a>
          </figcaption>
        </figure>
      </div>
    </section>
  );
}
