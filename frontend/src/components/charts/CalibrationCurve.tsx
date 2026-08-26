import React from "react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";

interface Props {
  data: Array<{ bin: number; predicted_pd: number; empirical_default_rate: number }>;
}

export const CalibrationCurve: React.FC<Props> = ({ data }) => {
  const chartData = data.map((d) => ({
    ...d,
    perfect_calibration: d.predicted_pd
  }));

  return (
    <div className="w-full h-72">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#16233b" />
          <XAxis dataKey="predicted_pd" stroke="#64748b" fontSize={11} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
          <YAxis stroke="#64748b" fontSize={11} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
          <Tooltip
            contentStyle={{ backgroundColor: "#0b1220", borderColor: "#223554", borderRadius: "8px" }}
            itemStyle={{ fontSize: "12px", fontFamily: "JetBrains Mono" }}
          />
          <Legend wrapperStyle={{ fontSize: "12px" }} />
          <Line
            type="monotone"
            dataKey="empirical_default_rate"
            name="Calibrated Isotonic Model"
            stroke="#10b981"
            strokeWidth={3}
            dot={{ r: 4, fill: "#10b981" }}
          />
          <Line
            type="monotone"
            dataKey="perfect_calibration"
            name="Ideal Reliability (Diagonal)"
            stroke="#64748b"
            strokeDasharray="4 4"
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};
