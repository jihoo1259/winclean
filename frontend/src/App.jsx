import { useEffect, useState } from "react"
import { AlertTriangle, Gauge, Shield, Sparkles, Trash2 } from "lucide-react"

const API_BASE = "http://127.0.0.1:27272"

const riskTone = {
  high: "bg-red-500/15 text-red-200 ring-1 ring-red-500/30",
  medium: "bg-amber-400/15 text-amber-100 ring-1 ring-amber-400/30",
  low: "bg-emerald-400/15 text-emerald-100 ring-1 ring-emerald-400/30",
}

function App() {
  const [mockMode, setMockMode] = useState(true)
  const [scan, setScan] = useState(null)
  const [recommend, setRecommend] = useState(null)
  const [rules, setRules] = useState([])
  const [selected, setSelected] = useState({})
  const [cleanupResult, setCleanupResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  useEffect(() => {
    refresh(mockMode)
  }, [])

  async function refresh(useMock) {
    setLoading(true)
    setError("")
    try {
      const suffix = useMock ? "?mock=true" : ""
      const [scanRes, rulesRes, recRes] = await Promise.all([
        fetch(`${API_BASE}/scan${suffix}`),
        fetch(`${API_BASE}/rules`),
        fetch(`${API_BASE}/recommend${suffix}`),
      ])
      const scanData = await scanRes.json()
      const rulesData = await rulesRes.json()
      const recData = await recRes.json()
      setScan(scanData)
      setRules(rulesData)
      setRecommend(recData)
      setSelected(
        Object.fromEntries((scanData.cleanup_candidates || []).map((item) => [item.id, item.safe])),
      )
    } catch (err) {
      setError("로컬 EXE API에 연결하지 못했습니다. FastAPI 서버를 실행했는지 확인해 주세요.")
    } finally {
      setLoading(false)
    }
  }

  async function handleCleanup() {
    if (!scan) return
    const actions = scan.cleanup_candidates
      .filter((item) => selected[item.id])
      .map((item) => ({
        id: item.id,
        label: item.label,
        type: item.type,
        admin_required: item.admin_required,
        safe: item.safe,
        metadata: {
          target: item.target,
        },
      }))

    const response = await fetch(`${API_BASE}/cleanup`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ dry_run: true, actions }),
    })
    const data = await response.json()
    setCleanupResult(data)
  }

  const statCards = recommend
    ? [
        { label: "보안 점수", value: recommend.security_score, icon: Shield, accent: "text-emerald-300" },
        { label: "성능 점수", value: recommend.performance_score, icon: Gauge, accent: "text-cyan-300" },
        { label: "정리 가능 항목", value: recommend.cleanup_item_count, icon: Trash2, accent: "text-amber-200" },
        { label: "High 위험", value: recommend.risk_summary.high, icon: AlertTriangle, accent: "text-red-300" },
      ]
    : []

  return (
    <div className="min-h-screen px-4 py-10 text-slate-100 sm:px-6 lg:px-10">
      <div className="mx-auto max-w-7xl space-y-8">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-8 shadow-glow backdrop-blur">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-3xl">
              <p className="mb-3 inline-flex items-center gap-2 rounded-full bg-accent/10 px-3 py-1 text-sm font-medium text-accent">
                <Sparkles size={16} />
                KISA 보고서 기반 분석
              </p>
              <h1 className="text-3xl font-semibold tracking-tight sm:text-5xl">Windows 클리너 · 보안 진단 대시보드</h1>
              <p className="mt-4 max-w-2xl text-sm leading-6 text-slate-300 sm:text-base">
                로컬 EXE가 수집한 시스템 상태를 기반으로 정리 대상과 보안 위험을 함께 보여줍니다. 기본 정리 모드는 dry-run이며,
                관리자 권한이 필요한 항목은 명확히 구분됩니다.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <button
                className="rounded-full border border-white/15 bg-white/10 px-4 py-2 text-sm font-medium text-white transition hover:bg-white/15"
                onClick={() => {
                  const next = !mockMode
                  setMockMode(next)
                  refresh(next)
                }}
              >
                {mockMode ? "Mock 모드" : "Live 모드"}
              </button>
              <button
                className="rounded-full bg-accent px-4 py-2 text-sm font-semibold text-slate-950 transition hover:brightness-110"
                onClick={() => refresh(mockMode)}
              >
                지금 다시 진단
              </button>
            </div>
          </div>
        </header>

        {error && <div className="rounded-3xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-100">{error}</div>}

        <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {statCards.map((card) => (
            <article key={card.label} className="rounded-[28px] border border-white/10 bg-panel/70 p-5 shadow-glow">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm text-slate-400">{card.label}</p>
                  <p className="mt-5 text-4xl font-semibold">{card.value}</p>
                </div>
                <card.icon className={card.accent} />
              </div>
            </article>
          ))}
        </section>

        <section className="grid gap-6 xl:grid-cols-[1.2fr,0.8fr]">
          <article className="rounded-[28px] border border-white/10 bg-panel/75 p-6 shadow-glow">
            <div className="mb-5 flex items-center justify-between">
              <h2 className="text-xl font-semibold">시스템 스냅샷</h2>
              <span className="rounded-full bg-white/8 px-3 py-1 text-xs uppercase tracking-[0.24em] text-slate-300">
                {scan?.source || "loading"}
              </span>
            </div>
            {loading || !scan ? (
              <p className="text-slate-400">시스템 정보를 불러오는 중입니다...</p>
            ) : (
              <div className="grid gap-3 sm:grid-cols-2">
                <Metric label="Windows 버전" value={scan.windows_version} />
                <Metric label="Windows 빌드" value={scan.windows_build} />
                <Metric label="업데이트 상태" value={scan.windows_update_status} />
                <Metric label="Defender" value={scan.defender_enabled ? "활성화" : "비활성화"} />
                <Metric label="RDP" value={scan.rdp_enabled ? "활성화" : "비활성화"} />
                <Metric label="프로세스 수" value={`${scan.running_process_count}개`} />
                <Metric label="RAM 사용량" value={`${scan.ram_usage_percent}%`} />
                <Metric label="설치 프로그램 수" value={`${scan.installed_programs.length}개 표시`} />
              </div>
            )}
            {scan?.admin_required_checks?.length > 0 && (
              <div className="mt-5 rounded-2xl border border-amber-400/30 bg-amber-400/10 p-4 text-sm text-amber-100">
                관리자 권한 권장: {scan.admin_required_checks.join(", ")}
              </div>
            )}
          </article>

          <article className="rounded-[28px] border border-white/10 bg-gradient-to-br from-cyan-500/10 via-slate-900 to-emerald-400/10 p-6 shadow-glow">
            <h2 className="text-xl font-semibold">정리 전후 비교</h2>
            <div className="mt-6 grid gap-3">
              <CompareRow before={`${scan?.running_process_count || "-"}개`} after={cleanupResult ? "정리 시 재측정 필요" : "대기 중"} label="실행 프로세스" />
              <CompareRow before={`${scan?.ram_usage_percent || "-"}%`} after={cleanupResult ? "정리 시 재측정 필요" : "대기 중"} label="RAM 사용량" />
              <CompareRow before={`${recommend?.cleanup_item_count || 0}개`} after={cleanupResult ? `${cleanupResult.executed.length}개 처리` : "미실행"} label="정리 후보" />
            </div>
            {cleanupResult && <p className="mt-5 text-sm text-slate-300">{cleanupResult.summary}</p>}
          </article>
        </section>

        <section className="grid gap-6 lg:grid-cols-[1fr,1fr]">
          <article className="rounded-[28px] border border-white/10 bg-panel/75 p-6 shadow-glow">
            <h2 className="text-xl font-semibold">KISA 룰 매칭 결과</h2>
            <div className="mt-5 space-y-4">
              {recommend?.recommendations?.map((item) => (
                <div key={item.rule_id} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <div className="flex flex-wrap items-center gap-3">
                    <h3 className="text-base font-semibold">{item.title}</h3>
                    <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${riskTone[item.risk]}`}>{item.risk}</span>
                    <span className="text-xs text-slate-400">{item.matched ? "위험 징후 있음" : "현재 두드러진 징후 없음"}</span>
                  </div>
                  {item.reasons.length > 0 && <p className="mt-3 text-sm text-slate-300">{item.reasons.join(" ")}</p>}
                  <p className="mt-2 text-sm text-accent">{item.recommend}</p>
                </div>
              ))}
            </div>
          </article>

          <article className="rounded-[28px] border border-white/10 bg-panel/75 p-6 shadow-glow">
            <h2 className="text-xl font-semibold">정리 후보</h2>
            <div className="mt-5 space-y-3">
              {scan?.cleanup_candidates?.map((item) => (
                <label key={item.id} className="flex cursor-pointer items-start gap-3 rounded-2xl border border-white/10 bg-white/5 p-4">
                  <input
                    type="checkbox"
                    checked={Boolean(selected[item.id])}
                    onChange={(event) => setSelected((prev) => ({ ...prev, [item.id]: event.target.checked }))}
                    className="mt-1 h-4 w-4 rounded border-white/30 bg-slate-900 text-accent focus:ring-accent"
                  />
                  <div className="flex-1">
                    <div className="flex flex-wrap gap-2">
                      <p className="font-medium">{item.label}</p>
                      {item.admin_required && <span className="rounded-full bg-amber-400/15 px-2 py-0.5 text-xs text-amber-100">관리자 권한</span>}
                      <span className="rounded-full bg-emerald-400/15 px-2 py-0.5 text-xs text-emerald-100">{item.type}</span>
                    </div>
                    <p className="mt-1 text-sm text-slate-400">{item.target}</p>
                  </div>
                </label>
              ))}
            </div>
            <div className="mt-5 flex flex-wrap gap-3">
              <button className="rounded-full bg-accent px-4 py-2 text-sm font-semibold text-slate-950" onClick={handleCleanup}>
                dry-run 정리 실행
              </button>
              <p className="self-center text-xs text-slate-400">시스템 필수 앱은 제외되고, 실제 삭제보다 비활성화 위주로 처리됩니다.</p>
            </div>
          </article>
        </section>

        <section className="grid gap-6 lg:grid-cols-[0.9fr,1.1fr]">
          <article className="rounded-[28px] border border-white/10 bg-panel/75 p-6 shadow-glow">
            <h2 className="text-xl font-semibold">시작프로그램</h2>
            <div className="mt-5 space-y-3">
              {scan?.startup_programs?.map((item) => (
                <div key={`${item.name}-${item.location}`} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="font-medium">{item.name}</p>
                    {item.suspicious && <span className="rounded-full bg-red-500/15 px-2 py-0.5 text-xs text-red-100">의심 항목</span>}
                  </div>
                  <p className="mt-2 text-sm text-slate-400">{item.command}</p>
                  <p className="mt-1 text-xs text-slate-500">{item.location}</p>
                </div>
              ))}
            </div>
          </article>

          <article className="rounded-[28px] border border-white/10 bg-panel/75 p-6 shadow-glow">
            <h2 className="text-xl font-semibold">KISA 보고서 기반 분석 근거</h2>
            <div className="mt-5 grid gap-3">
              {rules.map((rule) => (
                <div key={rule.id} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="font-medium">{rule.title}</p>
                    <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${riskTone[rule.risk]}`}>{rule.keyword}</span>
                  </div>
                  <p className="mt-2 text-sm text-slate-300">점검 기준: {rule.check}</p>
                  <p className="mt-1 text-sm text-accent">{rule.recommend}</p>
                </div>
              ))}
            </div>
          </article>
        </section>
      </div>
    </div>
  )
}

function Metric({ label, value }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-2 text-lg font-semibold">{value}</p>
    </div>
  )
}

function CompareRow({ label, before, after }) {
  return (
    <div className="grid grid-cols-[0.9fr,1fr,1fr] items-center gap-3 rounded-2xl border border-white/10 bg-white/5 p-4 text-sm">
      <span className="text-slate-300">{label}</span>
      <span className="rounded-xl bg-white/5 px-3 py-2 text-slate-200">전: {before}</span>
      <span className="rounded-xl bg-accent/10 px-3 py-2 text-accent">후: {after}</span>
    </div>
  )
}

export default App
