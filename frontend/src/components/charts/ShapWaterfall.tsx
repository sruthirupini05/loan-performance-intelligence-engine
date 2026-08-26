import React from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";

interface Props {
  data: Array<{ feature: string; shap_value: number; abs_shap: number; impact: string }>;
}

export const ShapWaterfall: React.FC<Props> = ({ data }) => {
  return (
    <div className="w-full h-72">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ top: 5, right: 30, left: 80, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#16233b" />
          <XAxis type="number" stroke="#64748b" fontSize={11} />
          <YAxis type="category" dataKey="feature" stroke="#94a3b8" fontSize={11} width={100} />
          <Tooltip
            contentStyle={{ backgroundColor: "#0b1220", borderColor: "#223554", borderRadius: "8px" }}
            itemStyle={{ fontSize: "12px", fontFamily: "JetBrains Mono" }}
          />
          <Bar dataKey="shap_value" name="SHAP Attribution (Log-Odds Impact)">
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.shap_value > 0 ? "#f97316" : "#10b981"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};
