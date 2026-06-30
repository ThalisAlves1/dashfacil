"use client";

import { useEffect, useState } from "react";
import type { ChangeEvent } from "react";
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { Upload, FileSpreadsheet, Loader2, AlertTriangle } from "lucide-react";

type Quality = {
  score: number;
  status: string;
  warnings: string[];
};

type ColumnAnalysis = {
  name: string;
  detected_type: string;
  suggested_role: string;
  empty_values: number;
  unique_values: number;
};

type Card = {
  id: string;
  title: string;
  value: string;
  raw_value?: number;
  type: string;
};

type ChartData = {
  label: string;
  value: number;
};

type Chart = {
  id: string;
  title: string;
  type: "bar" | "line" | "pie" | string;
  x_key: string;
  y_key: string;
  data: ChartData[];
};

type TableData = {
  id: string;
  title: string;
  type: string;
  columns: string[];
  data: Record<string, string | number | boolean | null>[];
};

type Dashboard = {
  title: string;
  dashboard_type: string;
  cards: Card[];
  charts: Chart[];
  tables: TableData[];
};

type ApiResponse = {
  filename: string;
  rows: number;
  columns_count: number;
  suggested_dashboard: string;
  quality: Quality;
  columns_analysis: ColumnAnalysis[];
  dashboard: Dashboard;
};
type SavedDashboard = {
  id: string;
  name: string;
  created_at: string;
  result: ApiResponse;
  dashboardTitle: string;
  hiddenCards: string[];
  hiddenCharts: string[];
};
const ROLE_OPTIONS = [
  { value: "period", label: "Data / Período" },
  { value: "revenue", label: "Valor / Faturamento" },
  { value: "quantity", label: "Quantidade" },
  { value: "product", label: "Produto" },
  { value: "seller", label: "Vendedor / Responsável" },
  { value: "customer", label: "Cliente" },
  { value: "location", label: "Localização" },
  { value: "status", label: "Status" },
  { value: "payment_method", label: "Forma de pagamento" },
  { value: "category", label: "Categoria" },
  { value: "metric", label: "Métrica numérica" },
  { value: "text", label: "Texto" },
  { value: "ignore", label: "Ignorar coluna" },
];

function formatCurrency(value: unknown) {
  const numberValue = Number(value || 0);

  return numberValue.toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
  });
}

export default function Home() {
  const [savedDashboards, setSavedDashboards] = useState<SavedDashboard[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<ApiResponse | null>(null);
  const [editableColumns, setEditableColumns] = useState<ColumnAnalysis[]>([]);
  const [dashboardTitle, setDashboardTitle] = useState("");
  const [hiddenCards, setHiddenCards] = useState<string[]>([]);
  const [hiddenCharts, setHiddenCharts] = useState<string[]>([]);
  const [isEditing, setIsEditing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  useEffect(() => {
  const saved = localStorage.getItem("dashfacil_dashboards");

  if (saved) {
    try {
      setSavedDashboards(JSON.parse(saved));
    } catch {
      setSavedDashboards([]);
    }
  }
}, []);

  async function handleGenerateDashboard() {
    if (!file) {
      setErrorMessage("Selecione uma planilha antes de continuar.");
      return;
    }

    setLoading(true);
    setErrorMessage("");
    setResult(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch("/api/dashboard/generate", {
        method: "POST",
        body: formData,
      });

      const responseText = await response.text();

let data;

try {
  data = JSON.parse(responseText);
} catch {
  throw new Error(responseText || "O backend retornou uma resposta inválida.");
}

if (!response.ok) {
  throw new Error(data.detail || "Erro ao gerar dashboard.");
}

      setResult(data);
      setEditableColumns(data.columns_analysis);
      setDashboardTitle(data.dashboard.title);
      setHiddenCards([]);
      setHiddenCharts([]);
      setIsEditing(false);
    } catch (error) {
      if (error instanceof Error) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("Erro inesperado ao gerar dashboard.");
      }
    } finally {
      setLoading(false);
    }
  }

  function handleColumnRoleChange(index: number, newRole: string) {
    setEditableColumns((currentColumns) =>
      currentColumns.map((column, columnIndex) =>
        columnIndex === index
          ? { ...column, suggested_role: newRole }
          : column
      )
    );
  }

  async function handleRegenerateWithMapping() {
    if (!file) {
      setErrorMessage("Selecione uma planilha antes de continuar.");
      return;
    }

    setLoading(true);
    setErrorMessage("");

    try {
      const formData = new FormData();
      formData.append("file", file);

      formData.append(
        "columns_mapping",
        JSON.stringify(
          editableColumns.map((column) => ({
            name: column.name,
            suggested_role: column.suggested_role,
          }))
        )
      );

      const response = await fetch("/api/dashboard/generate", {
        method: "POST",
        body: formData,
      });

      const responseText = await response.text();

let data;

try {
  data = JSON.parse(responseText);
} catch {
  throw new Error(responseText || "O backend retornou uma resposta inválida.");
}

if (!response.ok) {
  throw new Error(data.detail || "Erro ao gerar dashboard.");
}

      setResult(data);
      setEditableColumns(data.columns_analysis);
      setDashboardTitle(data.dashboard.title);
      setHiddenCards([]);
      setHiddenCharts([]);
      setIsEditing(false);
    } catch (error) {
      if (error instanceof Error) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("Erro inesperado ao gerar dashboard.");
      }
    } finally {
      setLoading(false);
    }
  }

  function toggleCardVisibility(cardId: string) {
    setHiddenCards((currentCards) =>
      currentCards.includes(cardId)
        ? currentCards.filter((id) => id !== cardId)
        : [...currentCards, cardId]
    );
  }

  function toggleChartVisibility(chartId: string) {
    setHiddenCharts((currentCharts) =>
      currentCharts.includes(chartId)
        ? currentCharts.filter((id) => id !== chartId)
        : [...currentCharts, chartId]
    );
  }

  function saveCurrentDashboard() {
  if (!result) {
    setErrorMessage("Gere um dashboard antes de salvar.");
    return;
  }

  const dashboardName =
    dashboardTitle || result.dashboard.title || "Dashboard sem título";

  const newSavedDashboard: SavedDashboard = {
    id: crypto.randomUUID(),
    name: dashboardName,
    created_at: new Date().toISOString(),
    result,
    dashboardTitle: dashboardName,
    hiddenCards,
    hiddenCharts,
  };

  const updatedDashboards = [newSavedDashboard, ...savedDashboards];

  setSavedDashboards(updatedDashboards);
  localStorage.setItem(
    "dashfacil_dashboards",
    JSON.stringify(updatedDashboards)
  );

  setErrorMessage("");
  alert("Dashboard salvo com sucesso!");
}

function openSavedDashboard(savedDashboard: SavedDashboard) {
  setResult(savedDashboard.result);
  setEditableColumns(savedDashboard.result.columns_analysis);
  setDashboardTitle(savedDashboard.dashboardTitle);
  setHiddenCards(savedDashboard.hiddenCards || []);
  setHiddenCharts(savedDashboard.hiddenCharts || []);
  setIsEditing(false);
  setErrorMessage("");
}

function deleteSavedDashboard(dashboardId: string) {
  const updatedDashboards = savedDashboards.filter(
    (dashboard) => dashboard.id !== dashboardId
  );

  setSavedDashboards(updatedDashboards);
  localStorage.setItem(
    "dashfacil_dashboards",
    JSON.stringify(updatedDashboards)
  );
}

  function renderChart(chart: Chart) {
    if (!chart.data || chart.data.length === 0) {
      return (
        <div className="flex h-64 items-center justify-center text-sm text-slate-500">
          Sem dados suficientes para este gráfico.
        </div>
      );
    }

    if (chart.type === "line") {
      return (
        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={chart.data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="label" />
            <YAxis />
            <Tooltip formatter={(value: unknown) => formatCurrency(value)} />
            <Line type="monotone" dataKey="value" strokeWidth={3} />
          </LineChart>
        </ResponsiveContainer>
      );
    }

    if (chart.type === "pie") {
      return (
        <ResponsiveContainer width="100%" height={280}>
          <PieChart>
            <Pie
              data={chart.data}
              dataKey="value"
              nameKey="label"
              outerRadius={95}
              label
            >
              {chart.data.map((_, index) => (
                <Cell key={`cell-${index}`} />
              ))}
            </Pie>
            <Tooltip formatter={(value: unknown) => formatCurrency(value)} />
          </PieChart>
        </ResponsiveContainer>
      );
    }

    return (
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={chart.data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="label" />
          <YAxis />
          <Tooltip formatter={(value: unknown) => formatCurrency(value)} />
          <Bar dataKey="value" />
        </BarChart>
      </ResponsiveContainer>
    );
  }

  return (
    <main className="min-h-screen bg-slate-100 px-6 py-8 text-slate-900">
      <div className="mx-auto max-w-7xl">
        <section className="mb-8 rounded-3xl bg-white p-8 shadow-sm">
          <div className="flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
            <div>
              <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-slate-100 px-4 py-2 text-sm font-medium text-slate-700">
                <FileSpreadsheet size={18} />
                DashFácil MVP
              </div>

              <h1 className="text-4xl font-bold tracking-tight text-slate-950">
                Transforme sua planilha em dashboard
              </h1>

              <p className="mt-3 max-w-2xl text-slate-600">
                Envie um arquivo Excel ou CSV e o sistema gera automaticamente
                cards, gráficos, rankings e uma prévia dos dados.
              </p>
            </div>

            <div className="rounded-2xl bg-slate-950 px-6 py-5 text-white">
              <p className="text-sm text-slate-300">Primeira versão</p>
              <p className="text-2xl font-bold">Dashboard de Vendas</p>
            </div>
          </div>
        </section>

        <section className="mb-8 rounded-3xl bg-white p-8 shadow-sm">
          <h2 className="mb-4 text-2xl font-bold">Enviar planilha</h2>

          <div className="grid gap-6 md:grid-cols-[1fr_auto] md:items-end">
            <label className="flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 p-8 text-center hover:bg-slate-100">
              <Upload className="mb-3" size={36} />

              <span className="font-semibold">
                {file ? file.name : "Clique para selecionar um arquivo"}
              </span>

              <span className="mt-1 text-sm text-slate-500">
                Formatos aceitos: .xlsx, .xls ou .csv
              </span>

              <input
                type="file"
                accept=".xlsx,.xls,.csv"
                className="hidden"
                onChange={(event: ChangeEvent<HTMLInputElement>) => {
                  const selectedFile = event.target.files?.[0] || null;
                  setFile(selectedFile);
                  setErrorMessage("");
                  setResult(null);
                  setEditableColumns([]);
                }}
              />
            </label>

            <button
              onClick={handleGenerateDashboard}
              disabled={loading}
              className="rounded-2xl bg-slate-950 px-8 py-4 font-bold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <Loader2 className="animate-spin" size={20} />
                  Gerando...
                </span>
              ) : (
                "Gerar dashboard"
              )}
            </button>
          </div>

          {errorMessage && (
            <div className="mt-5 flex items-center gap-2 rounded-2xl bg-red-50 p-4 text-red-700">
              <AlertTriangle size={20} />
              {errorMessage}
            </div>
          )}
        </section>

        {savedDashboards.length > 0 && (
  <section className="mb-8 rounded-3xl bg-white p-6 shadow-sm">
    <h2 className="mb-4 text-2xl font-bold">Dashboards salvos</h2>

    <div className="space-y-3">
      {savedDashboards.map((dashboard) => (
        <div
          key={dashboard.id}
          className="flex flex-col gap-3 rounded-2xl border border-slate-200 p-4 md:flex-row md:items-center md:justify-between"
        >
          <div>
            <p className="font-bold">{dashboard.name}</p>
            <p className="text-sm text-slate-500">
              Salvo em{" "}
              {new Date(dashboard.created_at).toLocaleString("pt-BR")}
            </p>
          </div>

          <div className="flex gap-2">
            <button
              onClick={() => openSavedDashboard(dashboard)}
              className="rounded-xl bg-slate-950 px-4 py-2 font-semibold text-white hover:bg-slate-800"
            >
              Abrir
            </button>

            <button
              onClick={() => deleteSavedDashboard(dashboard.id)}
              className="rounded-xl border border-red-300 px-4 py-2 font-semibold text-red-600 hover:bg-red-50"
            >
              Excluir
            </button>
          </div>
        </div>
      ))}
    </div>
  </section>
)}


        {result && (
          <>
            <section className="mb-8 grid gap-4 md:grid-cols-4">
              <div className="rounded-2xl bg-white p-5 shadow-sm">
                <p className="text-sm text-slate-500">Arquivo</p>
                <p className="mt-1 font-bold">{result.filename}</p>
              </div>

              <div className="rounded-2xl bg-white p-5 shadow-sm">
                <p className="text-sm text-slate-500">Linhas</p>
                <p className="mt-1 text-2xl font-bold">{result.rows}</p>
              </div>

              <div className="rounded-2xl bg-white p-5 shadow-sm">
                <p className="text-sm text-slate-500">Colunas</p>
                <p className="mt-1 text-2xl font-bold">
                  {result.columns_count}
                </p>
              </div>

              <div className="rounded-2xl bg-white p-5 shadow-sm">
                <p className="text-sm text-slate-500">Qualidade</p>
                <p className="mt-1 text-2xl font-bold">
                  {result.quality.score}% — {result.quality.status}
                </p>
              </div>
            </section>

            <section className="mb-8 rounded-3xl bg-white p-6 shadow-sm">
              <h3 className="mb-4 text-xl font-bold">Colunas identificadas</h3>

              <div className="overflow-x-auto">
                <table className="w-full border-collapse text-sm">
                  <thead>
                    <tr className="bg-slate-100">
                      <th className="border border-slate-200 px-3 py-2 text-left font-bold">
                        Coluna original
                      </th>
                      <th className="border border-slate-200 px-3 py-2 text-left font-bold">
                        Tipo identificado
                      </th>
                      <th className="border border-slate-200 px-3 py-2 text-left font-bold">
                        Função sugerida
                      </th>
                      <th className="border border-slate-200 px-3 py-2 text-left font-bold">
                        Vazios
                      </th>
                      <th className="border border-slate-200 px-3 py-2 text-left font-bold">
                        Valores únicos
                      </th>
                    </tr>
                  </thead>

                  <tbody>
                    {editableColumns.map((column, index) => (
                      <tr key={`${column.name}-${index}`}>
                        <td className="border border-slate-200 px-3 py-2 font-medium">
                          {column.name}
                        </td>

                        <td className="border border-slate-200 px-3 py-2">
                          {column.detected_type}
                        </td>

                        <td className="border border-slate-200 px-3 py-2">
                          <select
                            value={column.suggested_role}
                            onChange={(event: ChangeEvent<HTMLSelectElement>) =>
                              handleColumnRoleChange(index, event.target.value)
                            }
                            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2"
                          >
                            {ROLE_OPTIONS.map((option) => (
                              <option key={option.value} value={option.value}>
                                {option.label}
                              </option>
                            ))}
                          </select>
                        </td>

                        <td className="border border-slate-200 px-3 py-2">
                          {column.empty_values}
                        </td>

                        <td className="border border-slate-200 px-3 py-2">
                          {column.unique_values}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="mt-5 flex justify-end">
                <button
                  onClick={handleRegenerateWithMapping}
                  disabled={loading}
                  className="rounded-xl bg-slate-950 px-6 py-3 font-bold text-white hover:bg-slate-800 disabled:opacity-60"
                >
                  {loading ? "Gerando novamente..." : "Aplicar ajustes e gerar novamente"}
                </button>
              </div>
            </section>

            {result.quality.warnings.length > 0 && (
              <section className="mb-8 rounded-3xl bg-amber-50 p-6 text-amber-800">
                <h3 className="mb-3 font-bold">Avisos encontrados</h3>

                <ul className="list-inside list-disc">
                  {result.quality.warnings.map((warning, index) => (
                    <li key={`${warning}-${index}`}>{warning}</li>
                  ))}
                </ul>
              </section>
            )}

            <section className="mb-8 rounded-3xl bg-white p-8 shadow-sm">
              <div className="mb-6 flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-500">
                    Tipo sugerido: {result.suggested_dashboard}
                  </p>

                  {isEditing ? (
                    <input
                      value={dashboardTitle}
                      onChange={(event: ChangeEvent<HTMLInputElement>) =>
                        setDashboardTitle(event.target.value)
                      }
                      className="mt-2 w-full rounded-xl border border-slate-300 px-4 py-3 text-2xl font-bold"
                    />
                  ) : (
                    <h2 className="text-3xl font-bold">
                      {dashboardTitle || result.dashboard.title}
                    </h2>
                  )}
                </div>

                <div className="flex flex-wrap gap-3">
                  <button
                    onClick={() => setIsEditing((current) => !current)}
                    className="rounded-xl border border-slate-300 px-5 py-3 font-semibold text-slate-700 hover:bg-slate-100"
                  >
                    {isEditing ? "Concluir edição" : "Editar dashboard"}
                  </button>

                  <button
                    onClick={() => window.print()}
                    className="rounded-xl bg-slate-950 px-5 py-3 font-semibold text-white hover:bg-slate-800"
                  >
                     Exportar PDF
  </button>

  <button
    onClick={saveCurrentDashboard}
    className="rounded-xl bg-emerald-600 px-5 py-3 font-semibold text-white hover:bg-emerald-700"
  >
    Salvar dashboard
  </button>
</div>
              </div>

              {isEditing && (
                <div className="mb-6 rounded-2xl border border-slate-200 bg-slate-50 p-5">
                  <h3 className="mb-4 text-lg font-bold">Itens do dashboard</h3>

                  <div className="grid gap-6 md:grid-cols-2">
                    <div>
                      <p className="mb-3 font-semibold">Cards visíveis</p>

                      <div className="space-y-2">
                        {result.dashboard.cards.map((card) => (
                          <label key={card.id} className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              checked={!hiddenCards.includes(card.id)}
                              onChange={() => toggleCardVisibility(card.id)}
                            />
                            <span>{card.title}</span>
                          </label>
                        ))}
                      </div>
                    </div>

                    <div>
                      <p className="mb-3 font-semibold">Gráficos visíveis</p>

                      <div className="space-y-2">
                        {result.dashboard.charts
                .filter((chart) => !hiddenCharts.includes(chart.id))
                .map((chart) => (
                          <label key={chart.id} className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              checked={!hiddenCharts.includes(chart.id)}
                              onChange={() => toggleChartVisibility(chart.id)}
                            />
                            <span>{chart.title}</span>
                          </label>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              )}

              <div className="grid gap-4 md:grid-cols-4">
                {result.dashboard.cards
                  .filter((card) => !hiddenCards.includes(card.id))
                  .map((card) => (
                  <div
                    key={card.id}
                    className="rounded-2xl border border-slate-200 bg-slate-50 p-5"
                  >
                    <p className="text-sm text-slate-500">{card.title}</p>
                    <p className="mt-2 text-2xl font-bold text-slate-950">
                      {card.value}
                    </p>
                  </div>
                ))}
              </div>
            </section>

            <section className="mb-8 grid gap-6 lg:grid-cols-2">
              {result.dashboard.charts
                .filter((chart) => !hiddenCharts.includes(chart.id))
                .map((chart) => (
                <div
                  key={chart.id}
                  className="rounded-3xl bg-white p-6 shadow-sm"
                >
                  <h3 className="mb-4 text-xl font-bold">{chart.title}</h3>
                  {renderChart(chart)}
                </div>
              ))}
            </section>

            {result.dashboard.tables?.[0] && (
              <section className="rounded-3xl bg-white p-6 shadow-sm">
                <h3 className="mb-4 text-xl font-bold">
                  {result.dashboard.tables[0].title}
                </h3>

                <div className="overflow-x-auto">
                  <table className="w-full border-collapse text-sm">
                    <thead>
                      <tr className="bg-slate-100">
                        {result.dashboard.tables[0].columns.map((column) => (
                          <th
                            key={column}
                            className="border border-slate-200 px-3 py-2 text-left font-bold"
                          >
                            {column}
                          </th>
                        ))}
                      </tr>
                    </thead>

                    <tbody>
                      {result.dashboard.tables[0].data.map((row, rowIndex) => (
                        <tr key={rowIndex}>
                          {result.dashboard.tables[0].columns.map((column) => (
                            <td
                              key={column}
                              className="border border-slate-200 px-3 py-2"
                            >
                              {String(row[column] ?? "")}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            )}
          </>
        )}
      </div>
    </main>
  );
}
