// AI-Powered Teammate Recommendation and Selection System
// S.J.C. Institute of Technology, Chikkaballapur - Department of ISE
// Course: BIS536 Mini Project

const { useState, useEffect, useMemo } = React;

function App() {
  const [activeTab, setActiveTab] = useState("recommendations");
  const [students, setStudents] = useState([]);
  const [projects, setProjects] = useState([]);
  const [selectedProjectId, setSelectedProjectId] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [currentSynergy, setCurrentSynergy] = useState(null);
  const [loadingRecs, setLoadingRecs] = useState(false);
  const [notification, setNotification] = useState(null);
  
  // Weight configuration for the recommendation engine (Formula in Chapter 7.4)
  const [weights, setWeights] = useState({
    skill: 0.40,
    interest: 0.30,
    project_fit: 0.20,
    availability: 0.10
  });

  // Peer & Comparator state
  const [selectedPeerId, setSelectedPeerId] = useState(null);
  const [peerRecommendations, setPeerRecommendations] = useState([]);
  const [comparatorStudentA, setComparatorStudentA] = useState("");
  const [comparatorStudentB, setComparatorStudentB] = useState("");
  const [comparisonResult, setComparisonResult] = useState(null);

  // Evaluation & Benchmark state
  const [evalResults, setEvalResults] = useState(null);
  const [loadingEval, setLoadingEval] = useState(false);

  // Modals & Forms
  const [showNewStudentModal, setShowNewStudentModal] = useState(false);
  const [showNewProjectModal, setShowNewProjectModal] = useState(false);

  // Toast notification helper
  const showToast = (message, type = "success") => {
    setNotification({ message, type });
    setTimeout(() => setNotification(null), 4000);
  };

  // Initial Data Fetch
  const fetchAllData = async () => {
    try {
      const [sRes, pRes] = await Promise.all([
        fetch("/api/students"),
        fetch("/api/projects")
      ]);
      const sData = await sRes.json();
      const pData = await pRes.json();
      setStudents(sData.students || []);
      setProjects(pData.projects || []);

      if (pData.projects && pData.projects.length > 0 && !selectedProjectId) {
        setSelectedProjectId(pData.projects[0].id);
      }
      if (sData.students && sData.students.length > 0 && !selectedPeerId) {
        setSelectedPeerId(sData.students[0].id);
      }
    } catch (err) {
      console.error("Error fetching initial data:", err);
      showToast("Error connecting to backend API", "error");
    }
  };

  useEffect(() => {
    fetchAllData();
  }, []);

  // Fetch recommendations when project or weights change
  const fetchProjectRecommendations = async (projId) => {
    if (!projId) return;
    setLoadingRecs(true);
    try {
      const query = new URLSearchParams({
        w_skill: weights.skill,
        w_interest: weights.interest,
        w_project_fit: weights.project_fit,
        w_avail: weights.availability,
        top_k: 12
      });
      const res = await fetch(`/api/recommendations/project/${projId}?${query}`);
      const data = await res.json();
      if (data.status === "success") {
        setRecommendations(data.recommendations || []);
        setCurrentSynergy(data.current_team_synergy || null);
      }
    } catch (err) {
      console.error("Error fetching recommendations:", err);
    } finally {
      setLoadingRecs(false);
    }
  };

  useEffect(() => {
    if (selectedProjectId) {
      fetchProjectRecommendations(selectedProjectId);
    }
  }, [selectedProjectId, weights]);

  // Fetch Peer recommendations
  const fetchPeerRecs = async (studentId) => {
    if (!studentId) return;
    try {
      const res = await fetch(`/api/recommendations/peer/${studentId}?top_k=8`);
      const data = await res.json();
      if (data.status === "success") {
        setPeerRecommendations(data.recommendations || []);
      }
    } catch (err) {
      console.error("Error fetching peer recommendations:", err);
    }
  };

  useEffect(() => {
    if (selectedPeerId) {
      fetchPeerRecs(selectedPeerId);
    }
  }, [selectedPeerId]);

  // Fetch Evaluation Benchmark
  const runEvaluation = async () => {
    setLoadingEval(true);
    try {
      const query = new URLSearchParams({
        w_skill: weights.skill,
        w_interest: weights.interest,
        w_project_fit: weights.project_fit,
        w_avail: weights.availability
      });
      const res = await fetch(`/api/recommendations/evaluate?${query}`);
      const data = await res.json();
      if (data.status === "success") {
        setEvalResults(data.results);
        showToast("Model evaluation benchmark computed successfully!");
      }
    } catch (err) {
      console.error("Error running evaluation:", err);
    } finally {
      setLoadingEval(false);
    }
  };

  // Add Member to Team
  const handleAddMember = async (studentId, studentName) => {
    if (!selectedProjectId) return;
    try {
      const res = await fetch(`/api/projects/${selectedProjectId}/team/add`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ student_id: studentId, role: "Team Member" })
      });
      const data = await res.json();
      if (data.status === "success") {
        showToast(`${studentName} successfully added to the project team!`);
        await fetchAllData();
        fetchProjectRecommendations(selectedProjectId);
      } else {
        showToast(data.message || "Failed to add member", "error");
      }
    } catch (err) {
      showToast("Error adding student to team", "error");
    }
  };

  // Remove Member from Team
  const handleRemoveMember = async (studentId, studentName) => {
    if (!selectedProjectId) return;
    try {
      const res = await fetch(`/api/projects/${selectedProjectId}/team/remove`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ student_id: studentId })
      });
      const data = await res.json();
      if (data.status === "success") {
        showToast(`${studentName} removed from the team`);
        await fetchAllData();
        fetchProjectRecommendations(selectedProjectId);
      } else {
        showToast(data.message || "Cannot remove member", "error");
      }
    } catch (err) {
      showToast("Error removing member", "error");
    }
  };

  // Run Student Comparison
  const handleRunComparison = async () => {
    if (!comparatorStudentA || !comparatorStudentB) {
      showToast("Please select two students to compare", "error");
      return;
    }
    try {
      const res = await fetch(`/api/recommendations/compare?student_a=${comparatorStudentA}&student_b=${comparatorStudentB}`);
      const data = await res.json();
      if (data.status === "success") {
        setComparisonResult(data);
      } else {
        showToast(data.message || "Comparison failed", "error");
      }
    } catch (err) {
      showToast("Error executing comparison", "error");
    }
  };

  // Currently selected project object
  const activeProject = useMemo(() => {
    return projects.find(p => p.id === Number(selectedProjectId)) || null;
  }, [projects, selectedProjectId]);

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 font-sans text-slate-100">
      
      {/* Toast Alert */}
      {notification && (
        <div className="fixed bottom-6 right-6 z-50 flex items-center gap-3 px-5 py-3.5 rounded-xl shadow-2xl transition-all duration-300 border border-slate-700 bg-slate-800 text-slate-100">
          <span className={`w-3 h-3 rounded-full ${notification.type === "error" ? "bg-red-500" : "bg-emerald-400"}`}></span>
          <p className="text-sm font-medium">{notification.message}</p>
        </div>
      )}

      {/* Top Academic Institution Banner */}
      <header className="border-b border-slate-800/80 bg-slate-900/90 backdrop-blur sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3.5">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2.5">
                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                  BIS536 Mini Project
                </span>
                <span className="text-xs text-slate-400 font-medium">S.J.C. Institute of Technology, Chikkaballapur</span>
              </div>
              <h1 className="text-xl sm:text-2xl font-display font-extrabold text-white tracking-tight mt-1 flex items-center gap-2">
                <span className="bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
                  AI-Powered Teammate Recommendation & Selection System
                </span>
              </h1>
              <p className="text-xs text-slate-400 mt-0.5">
                Dept of Information Science & Engineering &bull; Guide: <strong className="text-slate-300">Dr. Ambika L G</strong> (Assoc. Prof.)
              </p>
            </div>

            {/* Project Authors Pill */}
            <div className="hidden lg:flex flex-col items-end text-xs text-slate-400 bg-slate-800/60 px-3.5 py-2 rounded-xl border border-slate-700/60">
              <span className="text-[11px] font-semibold text-indigo-300 uppercase tracking-wider mb-0.5">Project Team</span>
              <span>Meghana BN &bull; Nandu Shree SM</span>
              <span>Nayana M &bull; Poorvi N Swamy</span>
            </div>
          </div>

          {/* Navigation Tabs */}
          <nav className="flex space-x-1 sm:space-x-2 mt-4 overflow-x-auto border-t border-slate-800/80 pt-2.5">
            {[
              { id: "recommendations", label: "🎯 AI Recommendation Hub", count: recommendations.length },
              { id: "synergy", label: "👥 Team Synergy Studio", count: activeProject?.current_member_count || 0 },
              { id: "peer", label: "🔍 Peer Matcher" },
              { id: "students", label: "🎓 Student Directory", count: students.length },
              { id: "projects", label: "📁 Projects Portal", count: projects.length },
              { id: "evaluator", label: "📊 Algorithm & Evaluation" },
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-3.5 py-2 rounded-lg text-xs sm:text-sm font-medium transition-all whitespace-nowrap ${
                  activeTab === tab.id
                    ? "bg-indigo-600 text-white shadow-lg shadow-indigo-600/30"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
                }`}
              >
                <span>{tab.label}</span>
                {tab.count !== undefined && (
                  <span className={`text-[10px] px-1.5 py-0.5 rounded-full ${
                    activeTab === tab.id ? "bg-indigo-700 text-indigo-100" : "bg-slate-800 text-slate-400"
                  }`}>
                    {tab.count}
                  </span>
                )}
              </button>
            ))}
          </nav>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        
        {/* ================= TAB 1: AI RECOMMENDATION HUB ================= */}
        {activeTab === "recommendations" && (
          <div className="space-y-6">
            
            {/* Project Selector & Weight Tuner Card */}
            <div className="glass-panel p-5 rounded-2xl border border-slate-800">
              <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-slate-800">
                <div className="flex-1">
                  <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-1.5">
                    Target Project for AI Team Formation:
                  </label>
                  <select
                    value={selectedProjectId || ""}
                    onChange={(e) => setSelectedProjectId(Number(e.target.value))}
                    className="w-full max-w-xl px-3.5 py-2.5 rounded-xl text-sm bg-slate-900 border border-slate-700 text-white focus:ring-2 focus:ring-indigo-500 font-medium"
                  >
                    {projects.map(p => (
                      <option key={p.id} value={p.id}>
                        {p.title} (Domain: {p.domain})
                      </option>
                    ))}
                  </select>
                </div>

                {/* Team Status Pill */}
                {activeProject && (
                  <div className="flex items-center gap-3 bg-slate-900/80 px-4 py-2.5 rounded-xl border border-slate-800">
                    <div>
                      <span className="text-xs text-slate-400 block">Team Capacity</span>
                      <span className="text-sm font-bold text-white">
                        {activeProject.current_member_count || 1} / {activeProject.preferred_team_size} members
                      </span>
                    </div>
                    <div className="w-10 h-10 rounded-full flex items-center justify-center font-bold text-xs bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">
                      {Math.round(((activeProject.current_member_count || 1) / activeProject.preferred_team_size) * 100)}%
                    </div>
                  </div>
                )}
              </div>

              {/* Formula & Weight Customizer Accordion */}
              <div className="mt-4 pt-2">
                <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-indigo-300">Composite Compatibility Formula (Section 7.4):</span>
                    <code className="text-[11px] bg-slate-900 text-indigo-200 px-2.5 py-1 rounded-md border border-slate-800 font-mono">
                      Score = {weights.skill}×Skill + {weights.interest}×Interest + {weights.project_fit}×ProjFit + {weights.availability}×Avail
                    </code>
                  </div>

                  {/* Preset Weight Buttons */}
                  <div className="flex items-center gap-1.5 text-xs">
                    <span className="text-slate-400 text-[11px]">Presets:</span>
                    <button
                      onClick={() => setWeights({ skill: 0.40, interest: 0.30, project_fit: 0.20, availability: 0.10 })}
                      className="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]"
                    >
                      Default (Report 7.4)
                    </button>
                    <button
                      onClick={() => setWeights({ skill: 0.60, interest: 0.20, project_fit: 0.10, availability: 0.10 })}
                      className="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]"
                    >
                      Skill Heavy
                    </button>
                    <button
                      onClick={() => setWeights({ skill: 0.25, interest: 0.50, project_fit: 0.15, availability: 0.10 })}
                      className="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]"
                    >
                      Research/Domain
                    </button>
                  </div>
                </div>

                {/* Weight Sliders Grid */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 bg-slate-900/60 p-3 rounded-xl border border-slate-800/80">
                  <div>
                    <div className="flex justify-between text-xs text-slate-300 mb-1">
                      <span>Skill Match</span>
                      <strong className="text-indigo-400">{Math.round(weights.skill * 100)}%</strong>
                    </div>
                    <input
                      type="range"
                      min="0.05"
                      max="0.80"
                      step="0.05"
                      value={weights.skill}
                      onChange={(e) => setWeights({ ...weights, skill: parseFloat(e.target.value) })}
                      className="w-full"
                    />
                  </div>
                  <div>
                    <div className="flex justify-between text-xs text-slate-300 mb-1">
                      <span>Interest Similarity</span>
                      <strong className="text-purple-400">{Math.round(weights.interest * 100)}%</strong>
                    </div>
                    <input
                      type="range"
                      min="0.05"
                      max="0.80"
                      step="0.05"
                      value={weights.interest}
                      onChange={(e) => setWeights({ ...weights, interest: parseFloat(e.target.value) })}
                      className="w-full"
                    />
                  </div>
                  <div>
                    <div className="flex justify-between text-xs text-slate-300 mb-1">
                      <span>Project Fit</span>
                      <strong className="text-cyan-400">{Math.round(weights.project_fit * 100)}%</strong>
                    </div>
                    <input
                      type="range"
                      min="0.05"
                      max="0.80"
                      step="0.05"
                      value={weights.project_fit}
                      onChange={(e) => setWeights({ ...weights, project_fit: parseFloat(e.target.value) })}
                      className="w-full"
                    />
                  </div>
                  <div>
                    <div className="flex justify-between text-xs text-slate-300 mb-1">
                      <span>Availability Match</span>
                      <strong className="text-emerald-400">{Math.round(weights.availability * 100)}%</strong>
                    </div>
                    <input
                      type="range"
                      min="0.05"
                      max="0.80"
                      step="0.05"
                      value={weights.availability}
                      onChange={(e) => setWeights({ ...weights, availability: parseFloat(e.target.value) })}
                      className="w-full"
                    />
                  </div>
                </div>
              </div>

              {/* Active Project Required Skills Pills */}
              {activeProject && (
                <div className="mt-4 flex flex-wrap items-center gap-2 pt-2 border-t border-slate-800">
                  <span className="text-xs text-slate-400 font-semibold">Required Technical Skills:</span>
                  {(activeProject.required_skills || []).map((sk, idx) => {
                    const isCovered = currentSynergy && currentSynergy.covered_skills && currentSynergy.covered_skills[sk.toLowerCase()];
                    return (
                      <span
                        key={idx}
                        className={`text-xs px-2.5 py-1 rounded-md font-medium border flex items-center gap-1.5 ${
                          isCovered
                            ? "bg-emerald-950/40 text-emerald-300 border-emerald-800/60"
                            : "bg-red-950/40 text-red-300 border-red-800/60"
                        }`}
                      >
                        <span className={`w-1.5 h-1.5 rounded-full ${isCovered ? "bg-emerald-400" : "bg-red-400"}`}></span>
                        {sk}
                        <span className="text-[10px] text-slate-400">
                          {isCovered ? `(Covered)` : `(Missing)`}
                        </span>
                      </span>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Recommendations List Header */}
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold text-white flex items-center gap-2">
                  <span>Ranked Teammate Candidates</span>
                  <span className="text-xs font-normal text-slate-400">
                    (Powered by TF-IDF & Cosine Similarity Ranking)
                  </span>
                </h2>
                <p className="text-xs text-slate-400">
                  Candidates are ordered by overall compatibility score considering skills, interest similarity, and missing gaps.
                </p>
              </div>

              <button
                onClick={() => fetchProjectRecommendations(selectedProjectId)}
                disabled={loadingRecs}
                className="px-3 py-1.5 rounded-lg bg-indigo-600/30 hover:bg-indigo-600/50 text-indigo-200 text-xs font-medium border border-indigo-500/30 flex items-center gap-1.5"
              >
                <span>{loadingRecs ? "Computing..." : "🔄 Re-calculate Recommendations"}</span>
              </button>
            </div>

            {/* Candidate Cards Grid */}
            {loadingRecs ? (
              <div className="py-16 text-center">
                <div className="w-10 h-10 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
                <p className="text-sm text-slate-400">Running vectorization and cosine similarity matching...</p>
              </div>
            ) : recommendations.length === 0 ? (
              <div className="py-16 text-center glass-panel rounded-2xl border border-slate-800">
                <p className="text-base text-slate-300 font-medium">No candidates available</p>
                <p className="text-xs text-slate-500 mt-1">All qualified students may already belong to this team or no available students match.</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                {recommendations.map((cand, idx) => {
                  const score = cand.compatibility_percentage;
                  const isTopPick = idx === 0;
                  const scoreColor = score >= 65 ? "text-emerald-400 border-emerald-500/40 bg-emerald-500/10"
                                  : score >= 45 ? "text-indigo-400 border-indigo-500/40 bg-indigo-500/10"
                                  : "text-amber-400 border-amber-500/40 bg-amber-500/10";

                  return (
                    <div
                      key={cand.student_id}
                      className={`glass-card rounded-2xl p-5 flex flex-col justify-between relative overflow-hidden ${
                        isTopPick ? "border-indigo-500/60 ring-1 ring-indigo-500/30" : "border-slate-800"
                      }`}
                    >
                      {/* Top Pick Ribbon */}
                      {isTopPick && (
                        <div className="absolute top-0 right-0 bg-gradient-to-l from-indigo-600 to-purple-600 text-white text-[10px] font-extrabold uppercase px-3 py-1 rounded-bl-xl tracking-wider shadow">
                          ★ Best Match
                        </div>
                      )}

                      <div>
                        {/* Header: Name, USN, Score Ring */}
                        <div className="flex items-start justify-between gap-3 mb-3">
                          <div>
                            <div className="flex items-center gap-2">
                              <span className="text-xs font-mono font-bold text-slate-400">{cand.usn}</span>
                              <span className="text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-300">
                                Rank #{idx + 1}
                              </span>
                            </div>
                            <h3 className="text-base font-bold text-white mt-0.5">{cand.name}</h3>
                            <p className="text-xs text-indigo-300 font-medium">{cand.preferred_role}</p>
                          </div>

                          {/* Circular Compatibility Score Badge */}
                          <div className={`flex flex-col items-center justify-center w-14 h-14 rounded-2xl border ${scoreColor}`}>
                            <span className="text-base font-extrabold leading-none">{score}%</span>
                            <span className="text-[9px] font-semibold uppercase tracking-wider opacity-80 mt-0.5">Match</span>
                          </div>
                        </div>

                        {/* Breakdown Progress Bars */}
                        <div className="space-y-1.5 my-3 bg-slate-900/60 p-2.5 rounded-xl border border-slate-800/80">
                          <div className="flex items-center justify-between text-[11px] text-slate-400">
                            <span>Skill Coverage</span>
                            <span className="font-semibold text-slate-200">{Math.round(cand.breakdown.skill_match * 100)}%</span>
                          </div>
                          <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                            <div className="bg-indigo-500 h-full rounded-full" style={{ width: `${cand.breakdown.skill_match * 100}%` }}></div>
                          </div>

                          <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                            <span>Interest & Domain Fit</span>
                            <span className="font-semibold text-slate-200">{Math.round(cand.breakdown.interest_similarity * 100)}%</span>
                          </div>
                          <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                            <div className="bg-purple-500 h-full rounded-full" style={{ width: `${cand.breakdown.interest_similarity * 100}%` }}></div>
                          </div>

                          <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                            <span>Project & Role Fit</span>
                            <span className="font-semibold text-slate-200">{Math.round(cand.breakdown.project_requirement_fit * 100)}%</span>
                          </div>
                          <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                            <div className="bg-cyan-500 h-full rounded-full" style={{ width: `${cand.breakdown.project_requirement_fit * 100}%` }}></div>
                          </div>
                        </div>

                        {/* Matched Skills & Complementary Skills */}
                        <div className="space-y-2 mb-3">
                          {cand.matched_skills && cand.matched_skills.length > 0 && (
                            <div>
                              <span className="text-[11px] font-semibold text-emerald-400 uppercase tracking-wider block mb-1">
                                ✓ Matched Required Skills:
                              </span>
                              <div className="flex flex-wrap gap-1">
                                {cand.matched_skills.map((s, sIdx) => (
                                  <span key={sIdx} className="badge-match text-[11px] px-2 py-0.5 rounded-md font-medium">
                                    {s}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {cand.complementary_skills && cand.complementary_skills.length > 0 && (
                            <div>
                              <span className="text-[11px] font-semibold text-purple-400 uppercase tracking-wider block mb-1">
                                ★ Fills Team Skill Gap:
                              </span>
                              <div className="flex flex-wrap gap-1">
                                {cand.complementary_skills.map((cs, csIdx) => (
                                  <span key={csIdx} className="badge-comp text-[11px] px-2 py-0.5 rounded-md font-medium">
                                    {cs}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>

                        {/* AI Explanation Highlights */}
                        {cand.explanations && cand.explanations.length > 0 && (
                          <div className="bg-slate-900/80 p-2.5 rounded-xl border border-slate-800/80 mb-4">
                            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block mb-1">
                              💡 Recommendation Insights
                            </span>
                            <ul className="text-xs text-slate-300 space-y-1">
                              {cand.explanations.slice(0, 2).map((exp, eIdx) => (
                                <li key={eIdx} className="flex items-start gap-1.5">
                                  <span className="text-indigo-400">•</span>
                                  <span>{exp}</span>
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>

                      {/* Add to Team Button */}
                      <button
                        onClick={() => handleAddMember(cand.student_id, cand.name)}
                        className="w-full py-2.5 px-4 rounded-xl bg-gradient-to-r from-indigo-600 to-indigo-700 hover:from-indigo-500 hover:to-indigo-600 text-white font-semibold text-xs transition-all shadow-md shadow-indigo-600/20 flex items-center justify-center gap-2"
                      >
                        <span>➕ Add to Project Team</span>
                      </button>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}

        {/* ================= TAB 2: TEAM SYNERGY STUDIO ================= */}
        {activeTab === "synergy" && (
          <div className="space-y-6">
            <div className="glass-panel p-5 rounded-2xl border border-slate-800">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-800">
                <div>
                  <h2 className="text-xl font-bold text-white flex items-center gap-2">
                    <span>Team Composition & Synergy Studio</span>
                  </h2>
                  <p className="text-xs text-slate-400 mt-1">
                    Evaluates skill coverage, role diversity, and overall workload balance for the selected project.
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <select
                    value={selectedProjectId || ""}
                    onChange={(e) => setSelectedProjectId(Number(e.target.value))}
                    className="px-3 py-2 rounded-xl text-xs bg-slate-900 border border-slate-700 text-white font-medium"
                  >
                    {projects.map(p => (
                      <option key={p.id} value={p.id}>{p.title}</option>
                    ))}
                  </select>
                </div>
              </div>

              {/* High Level Synergy Metrics */}
              {currentSynergy && (
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-5">
                  <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800">
                    <span className="text-xs text-slate-400 block mb-1">Team Synergy Index</span>
                    <div className="flex items-baseline gap-2">
                      <span className="text-2xl font-extrabold text-indigo-400">{currentSynergy.synergy_percentage}%</span>
                      <span className="text-xs text-slate-500 font-medium">/ 100%</span>
                    </div>
                    <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
                      <div className="bg-indigo-500 h-full rounded-full" style={{ width: `${currentSynergy.synergy_percentage}%` }}></div>
                    </div>
                  </div>

                  <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800">
                    <span className="text-xs text-slate-400 block mb-1">Skill Coverage</span>
                    <div className="flex items-baseline gap-2">
                      <span className="text-2xl font-extrabold text-emerald-400">{currentSynergy.coverage_percentage}%</span>
                      <span className="text-xs text-slate-500 font-medium">of requirements</span>
                    </div>
                    <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
                      <div className="bg-emerald-500 h-full rounded-full" style={{ width: `${currentSynergy.coverage_percentage}%` }}></div>
                    </div>
                  </div>

                  <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800">
                    <span className="text-xs text-slate-400 block mb-1">Avg Weekly Commitment</span>
                    <div className="flex items-baseline gap-2">
                      <span className="text-2xl font-extrabold text-cyan-400">{currentSynergy.average_availability_hours}</span>
                      <span className="text-xs text-slate-500 font-medium">hours / week</span>
                    </div>
                    <span className="text-[10px] text-slate-400 block mt-2">Target: 15 hrs / member</span>
                  </div>

                  <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800">
                    <span className="text-xs text-slate-400 block mb-1">Team Size Status</span>
                    <div className="flex items-baseline gap-2">
                      <span className="text-2xl font-extrabold text-white">
                        {currentSynergy.team_size} / {currentSynergy.preferred_size}
                      </span>
                      <span className={`text-xs font-semibold ${currentSynergy.is_complete ? "text-emerald-400" : "text-amber-400"}`}>
                        {currentSynergy.is_complete ? "Team Full" : "Slots Open"}
                      </span>
                    </div>
                    <span className="text-[10px] text-slate-400 block mt-2">
                      {currentSynergy.preferred_size - currentSynergy.team_size > 0
                        ? `${currentSynergy.preferred_size - currentSynergy.team_size} member(s) needed`
                        : "Ready for project execution"}
                    </span>
                  </div>
                </div>
              )}
            </div>

            {/* Current Assembled Team Members */}
            <div>
              <h3 className="text-base font-bold text-white mb-3 flex items-center justify-between">
                <span>Assembled Team Members</span>
                <span className="text-xs font-normal text-slate-400">
                  Leader & Collaborators assigned to this project
                </span>
              </h3>

              {activeProject && (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  {/* Fetch Team from project */}
                  {students.filter(s => s.team_id && s.team_id === activeProject.team_id).map((member, idx) => (
                    <div key={member.id} className="glass-card p-4 rounded-2xl border border-slate-800 flex flex-col justify-between">
                      <div>
                        <div className="flex items-center justify-between mb-2">
                          <span className="text-xs font-mono font-bold text-indigo-400">{member.usn}</span>
                          <span className={`text-[10px] px-2 py-0.5 rounded-full font-semibold ${
                            idx === 0 ? "bg-amber-500/20 text-amber-300 border border-amber-500/30" : "bg-slate-800 text-slate-300"
                          }`}>
                            {idx === 0 ? "★ Team Leader" : "Team Member"}
                          </span>
                        </div>
                        <h4 className="text-sm font-bold text-white">{member.name}</h4>
                        <p className="text-xs text-slate-400 mt-0.5">{member.preferred_role}</p>
                        
                        <div className="mt-3">
                          <span className="text-[10px] text-slate-400 uppercase font-semibold block mb-1">Key Skills:</span>
                          <div className="flex flex-wrap gap-1">
                            {(member.technical_skills || []).slice(0, 4).map((sk, skIdx) => (
                              <span key={skIdx} className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                                {sk}
                              </span>
                            ))}
                          </div>
                        </div>

                        <div className="mt-3 pt-2 border-t border-slate-800/80 text-[11px] text-slate-400 flex justify-between">
                          <span>Availability:</span>
                          <strong className="text-slate-200">{member.availability_hours_per_week} hrs/wk</strong>
                        </div>
                      </div>

                      {/* Remove Member (Leader cannot be removed) */}
                      {idx !== 0 && (
                        <button
                          onClick={() => handleRemoveMember(member.id, member.name)}
                          className="mt-4 w-full py-1.5 px-3 rounded-lg bg-red-950/40 hover:bg-red-900/60 text-red-300 border border-red-800/50 text-xs font-medium transition"
                        >
                          Remove from Team
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Skills Matrix & Gaps */}
            {currentSynergy && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                
                {/* Covered Skills Breakdown */}
                <div className="glass-panel p-5 rounded-2xl border border-slate-800">
                  <h4 className="text-sm font-bold text-white mb-2 flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-emerald-400"></span>
                    <span>Covered Project Skills Matrix</span>
                  </h4>
                  <p className="text-xs text-slate-400 mb-4">Shows which team members satisfy each required project capability.</p>

                  <div className="space-y-2.5">
                    {Object.keys(currentSynergy.covered_skills || {}).map((sk, idx) => (
                      <div key={idx} className="bg-slate-900/70 p-3 rounded-xl border border-slate-800 flex items-center justify-between">
                        <span className="text-xs font-semibold text-emerald-300 uppercase">{sk}</span>
                        <div className="flex items-center gap-1.5">
                          {currentSynergy.covered_skills[sk].map((name, nIdx) => (
                            <span key={nIdx} className="text-[11px] px-2 py-0.5 rounded-md bg-slate-800 text-slate-200 font-medium">
                              {name}
                            </span>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Missing Skills Alert */}
                <div className="glass-panel p-5 rounded-2xl border border-slate-800">
                  <h4 className="text-sm font-bold text-white mb-2 flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-red-400"></span>
                    <span>Missing Skills & Skill Gaps</span>
                  </h4>
                  <p className="text-xs text-slate-400 mb-4">Project requirements not yet covered by current team members.</p>

                  {(!currentSynergy.missing_skills || currentSynergy.missing_skills.length === 0) ? (
                    <div className="bg-emerald-950/20 border border-emerald-800/40 p-4 rounded-xl text-center">
                      <p className="text-emerald-300 text-xs font-semibold">🎉 All required technical skills are fully covered!</p>
                      <p className="text-[11px] text-slate-400 mt-1">The team has a complete balance for execution.</p>
                    </div>
                  ) : (
                    <div className="space-y-2">
                      {currentSynergy.missing_skills.map((ms, idx) => (
                        <div key={idx} className="bg-red-950/20 border border-red-800/40 p-3 rounded-xl flex items-center justify-between">
                          <span className="text-xs font-bold text-red-300">{ms}</span>
                          <button
                            onClick={() => setActiveTab("recommendations")}
                            className="text-[11px] px-2.5 py-1 rounded bg-indigo-600 hover:bg-indigo-500 text-white font-medium"
                          >
                            Find Candidate →
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        )}

        {/* ================= TAB 3: PEER MATCHER & COMPARATOR ================= */}
        {activeTab === "peer" && (
          <div className="space-y-6">
            
            {/* Student Side-by-Side Comparator */}
            <div className="glass-panel p-5 rounded-2xl border border-slate-800">
              <h2 className="text-lg font-bold text-white mb-1">🤝 Student-to-Student Compatibility Comparator</h2>
              <p className="text-xs text-slate-400 mb-4">
                Select any two students to compare their mutual skill overlap, complementary strengths, and domain compatibility.
              </p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-1">Student A:</label>
                  <select
                    value={comparatorStudentA}
                    onChange={(e) => setComparatorStudentA(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl text-sm bg-slate-900 border border-slate-700 text-white font-medium"
                  >
                    <option value="">Select Student A</option>
                    {students.map(s => (
                      <option key={s.id} value={s.id}>{s.name} ({s.usn}) - {s.preferred_role}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-1">Student B:</label>
                  <select
                    value={comparatorStudentB}
                    onChange={(e) => setComparatorStudentB(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl text-sm bg-slate-900 border border-slate-700 text-white font-medium"
                  >
                    <option value="">Select Student B</option>
                    {students.map(s => (
                      <option key={s.id} value={s.id}>{s.name} ({s.usn}) - {s.preferred_role}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="mt-4 flex justify-end">
                <button
                  onClick={handleRunComparison}
                  className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold shadow-lg shadow-indigo-600/30"
                >
                  Analyze Mutual Compatibility
                </button>
              </div>

              {/* Comparison Results Card */}
              {comparisonResult && (
                <div className="mt-6 pt-5 border-t border-slate-800 bg-slate-900/60 p-5 rounded-xl">
                  <div className="flex flex-col sm:flex-row items-center justify-between gap-4 mb-4">
                    <div>
                      <h3 className="text-base font-bold text-white">
                        {comparisonResult.student_a.name} &amp; {comparisonResult.student_b.name}
                      </h3>
                      <p className="text-xs text-slate-400">Pairwise Team Synergy Analysis</p>
                    </div>

                    <div className="flex items-center gap-3 bg-slate-800 px-4 py-2 rounded-xl">
                      <span className="text-xs text-slate-400">Pair Compatibility:</span>
                      <strong className="text-xl font-extrabold text-indigo-400">
                        {comparisonResult.compatibility.compatibility_percentage}%
                      </strong>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                    <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                      <span className="font-semibold text-emerald-400 uppercase block mb-1">Common Technical Skills:</span>
                      <div className="flex flex-wrap gap-1">
                        {comparisonResult.common_skills.length > 0 ? (
                          comparisonResult.common_skills.map((s, idx) => (
                            <span key={idx} className="badge-match text-[10px] px-2 py-0.5 rounded">{s}</span>
                          ))
                        ) : (
                          <span className="text-slate-500 text-[11px]">No exact overlapping skills (high complementarity)</span>
                        )}
                      </div>
                    </div>

                    <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                      <span className="font-semibold text-purple-400 uppercase block mb-1">Shared Interest Domains:</span>
                      <div className="flex flex-wrap gap-1">
                        {comparisonResult.common_interests.length > 0 ? (
                          comparisonResult.common_interests.map((it, idx) => (
                            <span key={idx} className="badge-comp text-[10px] px-2 py-0.5 rounded">{it}</span>
                          ))
                        ) : (
                          <span className="text-slate-500 text-[11px]">Cross-disciplinary interests</span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Peer Recommendations for Single Student */}
            <div className="glass-panel p-5 rounded-2xl border border-slate-800">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
                <div>
                  <h3 className="text-base font-bold text-white">Find Ideal Collaborators for a Student</h3>
                  <p className="text-xs text-slate-400">Recommends peers with complementary strengths for project ideation.</p>
                </div>

                <select
                  value={selectedPeerId || ""}
                  onChange={(e) => setSelectedPeerId(Number(e.target.value))}
                  className="px-3 py-2 rounded-xl text-xs bg-slate-900 border border-slate-700 text-white font-medium"
                >
                  {students.map(s => (
                    <option key={s.id} value={s.id}>{s.name} ({s.usn})</option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {peerRecommendations.map((cand, idx) => (
                  <div key={cand.student_id} className="glass-card p-4 rounded-xl border border-slate-800 flex flex-col justify-between">
                    <div>
                      <div className="flex items-center justify-between mb-1.5">
                        <span className="text-[11px] font-mono text-slate-400 font-semibold">{cand.usn}</span>
                        <span className="text-xs font-extrabold text-indigo-400">{cand.compatibility_percentage}%</span>
                      </div>
                      <h4 className="text-sm font-bold text-white">{cand.name}</h4>
                      <p className="text-xs text-indigo-300">{cand.preferred_role}</p>

                      <div className="mt-2.5">
                        <span className="text-[10px] text-slate-500 uppercase font-semibold block mb-1">Skills:</span>
                        <div className="flex flex-wrap gap-1">
                          {(cand.technical_skills || []).slice(0, 3).map((sk, sIdx) => (
                            <span key={sIdx} className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">
                              {sk}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="mt-3 pt-2 border-t border-slate-800 text-[10px] text-slate-400">
                      Match factor: {Math.round(cand.breakdown.skill_match * 100)}% skill fit
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* ================= TAB 4: STUDENT DIRECTORY ================= */}
        {activeTab === "students" && (
          <div className="space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h2 className="text-xl font-bold text-white">Student Profiles &amp; Skill Directory</h2>
                <p className="text-xs text-slate-400">Information Science &amp; Engineering Department Student Roster</p>
              </div>

              <button
                onClick={() => setShowNewStudentModal(true)}
                className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-md flex items-center gap-1.5"
              >
                <span>➕ Register Student Profile</span>
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
              {students.map(s => (
                <div key={s.id} className="glass-card p-5 rounded-2xl border border-slate-800 flex flex-col justify-between">
                  <div>
                    <div className="flex items-start justify-between mb-3">
                      <div>
                        <span className="text-xs font-mono font-bold text-indigo-400">{s.usn}</span>
                        <h3 className="text-base font-bold text-white mt-0.5">{s.name}</h3>
                        <p className="text-xs text-slate-400">{s.preferred_role}</p>
                      </div>

                      <span className={`text-[10px] px-2.5 py-1 rounded-full font-semibold ${
                        s.team_id ? "bg-purple-950/50 text-purple-300 border border-purple-800/60" : "bg-emerald-950/50 text-emerald-300 border border-emerald-800/60"
                      }`}>
                        {s.team_id ? "Teamed" : "Available"}
                      </span>
                    </div>

                    <p className="text-xs text-slate-300 line-clamp-2 mb-3">{s.bio || "Student in Department of ISE."}</p>

                    <div className="space-y-2 mb-3">
                      <div>
                        <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-1">Technical Skills:</span>
                        <div className="flex flex-wrap gap-1">
                          {(s.technical_skills || []).map((sk, idx) => (
                            <span key={idx} className="text-[11px] px-2 py-0.5 rounded-md bg-slate-800 text-slate-200">
                              {sk}
                            </span>
                          ))}
                        </div>
                      </div>

                      <div>
                        <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-1">Interests:</span>
                        <div className="flex flex-wrap gap-1">
                          {(s.interests || []).map((it, idx) => (
                            <span key={idx} className="text-[11px] px-2 py-0.5 rounded-md bg-slate-900 border border-slate-800 text-indigo-300">
                              {it}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs text-slate-400">
                    <span>Availability: <strong className="text-slate-200">{s.availability_hours_per_week} hrs/wk</strong></span>
                    <span>Sem: <strong className="text-slate-200">{s.semester}</strong></span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ================= TAB 5: PROJECTS PORTAL ================= */}
        {activeTab === "projects" && (
          <div className="space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h2 className="text-xl font-bold text-white">Academic Mini Projects Portal</h2>
                <p className="text-xs text-slate-400">Active projects registered by student project leaders and faculty.</p>
              </div>

              <button
                onClick={() => setShowNewProjectModal(true)}
                className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-md flex items-center gap-1.5"
              >
                <span>➕ Create New Project</span>
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              {projects.map(p => (
                <div key={p.id} className="glass-panel p-5 rounded-2xl border border-slate-800 flex flex-col justify-between">
                  <div>
                    <div className="flex items-start justify-between gap-3 mb-2">
                      <span className="text-xs font-semibold text-indigo-400 bg-indigo-950/40 border border-indigo-800/40 px-2.5 py-0.5 rounded-full">
                        {p.domain}
                      </span>
                      <span className="text-xs font-bold text-slate-300 bg-slate-800 px-2.5 py-0.5 rounded-full">
                        {p.current_member_count || 1} / {p.preferred_team_size} Members
                      </span>
                    </div>

                    <h3 className="text-base font-bold text-white mb-1.5">{p.title}</h3>
                    <p className="text-xs text-slate-300 leading-relaxed mb-4">{p.description}</p>

                    <div className="mb-4">
                      <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-1">Required Skills:</span>
                      <div className="flex flex-wrap gap-1">
                        {(p.required_skills || []).map((sk, idx) => (
                          <span key={idx} className="text-xs px-2.5 py-1 rounded-md bg-slate-900 border border-slate-700 text-slate-200">
                            {sk}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>

                  <div className="pt-3 border-t border-slate-800 flex items-center justify-between">
                    <span className="text-xs text-slate-400">
                      Creator: <strong className="text-slate-300">{p.creator_name || "Leader"}</strong>
                    </span>
                    <button
                      onClick={() => {
                        setSelectedProjectId(p.id);
                        setActiveTab("recommendations");
                      }}
                      className="px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold"
                    >
                      Find Teammates →
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ================= TAB 6: MODEL & EVALUATION BENCHMARK ================= */}
        {activeTab === "evaluator" && (
          <div className="space-y-6">
            <div className="glass-panel p-5 rounded-2xl border border-slate-800">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-800">
                <div>
                  <h2 className="text-xl font-bold text-white">Machine Learning &amp; Evaluation Benchmark</h2>
                  <p className="text-xs text-slate-400 mt-1">
                    Direct validation of Chapter 7.4 (Similarity Formula) and Chapter 7.6 (Precision@K, Recall@K, AI vs Random selection).
                  </p>
                </div>

                <button
                  onClick={runEvaluation}
                  disabled={loadingEval}
                  className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white text-xs font-bold shadow-lg shadow-indigo-600/30"
                >
                  {loadingEval ? "Computing Benchmarks..." : "⚡ Run Model Benchmark Suite"}
                </button>
              </div>

              {/* Formula & Architecture Visualizer */}
              <div className="mt-5 grid grid-cols-1 lg:grid-cols-2 gap-5">
                <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800">
                  <h3 className="text-sm font-bold text-indigo-300 mb-2">Mathematical Formulation (Section 7.4)</h3>
                  <p className="text-xs text-slate-300 leading-relaxed mb-3">
                    The recommendation engine uses Scikit-Learn to construct TF-IDF representations of candidate profiles and project goals, applying sublinear term frequency scaling and Cosine Similarity:
                  </p>
                  <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 text-xs font-mono text-indigo-200 space-y-1">
                    <div>Score = w₁·SkillMatch + w₂·InterestSim + w₃·ProjFit + w₄·AvailMatch</div>
                    <div className="text-[11px] text-slate-400 pt-1">
                      CosineSim(u, v) = (u · v) / (||u||₂ · ||v||₂)
                    </div>
                  </div>
                </div>

                <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800">
                  <h3 className="text-sm font-bold text-purple-300 mb-2">Complementary Skill Synergy</h3>
                  <p className="text-xs text-slate-300 leading-relaxed">
                    Rather than merely selecting candidates identical to existing members, the system awards an incremental synergy bonus when a candidate satisfies project requirements that are currently <strong>uncovered</strong> by existing team members.
                  </p>
                </div>
              </div>

              {/* Evaluation Results Cards */}
              {evalResults && (
                <div className="mt-6 pt-5 border-t border-slate-800 space-y-6">
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                    <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 text-center">
                      <span className="text-xs text-slate-400 block mb-1">Precision@3</span>
                      <strong className="text-2xl font-extrabold text-emerald-400">
                        {Math.round(evalResults.precision_at_k["P@3"] * 100)}%
                      </strong>
                      <span className="text-[10px] text-slate-500 block mt-1">Top-3 candidates relevant</span>
                    </div>

                    <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 text-center">
                      <span className="text-xs text-slate-400 block mb-1">Recall@3</span>
                      <strong className="text-2xl font-extrabold text-indigo-400">
                        {Math.round(evalResults.recall_at_k["R@3"] * 100)}%
                      </strong>
                      <span className="text-[10px] text-slate-500 block mt-1">All relevant captured</span>
                    </div>

                    <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 text-center">
                      <span className="text-xs text-slate-400 block mb-1">Mean Reciprocal Rank (MRR)</span>
                      <strong className="text-2xl font-extrabold text-cyan-400">
                        {evalResults.mean_reciprocal_rank}
                      </strong>
                      <span className="text-[10px] text-slate-500 block mt-1">First hit ranking speed</span>
                    </div>

                    <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 text-center">
                      <span className="text-xs text-slate-400 block mb-1">Skill Coverage Gain</span>
                      <strong className="text-2xl font-extrabold text-purple-400">
                        {evalResults.team_coverage_comparison.improvement_factor}x
                      </strong>
                      <span className="text-[10px] text-slate-500 block mt-1">vs Random Friend Selection</span>
                    </div>
                  </div>

                  {/* AI vs Random Selection Visual Comparison */}
                  <div className="bg-slate-900/90 p-5 rounded-xl border border-slate-800">
                    <h3 className="text-sm font-bold text-white mb-2">
                      Empirical Comparison: AI Recommendation vs Traditional Random/Friend Selection
                    </h3>
                    <p className="text-xs text-slate-400 mb-4">
                      Testing project skill requirement coverage across all simulated student groups:
                    </p>

                    <div className="space-y-4">
                      <div>
                        <div className="flex justify-between text-xs font-semibold mb-1">
                          <span className="text-emerald-400">🤖 AI-Assisted Recommendation Team:</span>
                          <strong className="text-emerald-300">{evalResults.team_coverage_comparison.ai_assisted_average_coverage}% Coverage</strong>
                        </div>
                        <div className="w-full bg-slate-800 h-3 rounded-full overflow-hidden">
                          <div
                            className="bg-emerald-500 h-full rounded-full transition-all duration-700"
                            style={{ width: `${evalResults.team_coverage_comparison.ai_assisted_average_coverage}%` }}
                          ></div>
                        </div>
                      </div>

                      <div>
                        <div className="flex justify-between text-xs font-semibold mb-1">
                          <span className="text-red-400">🎲 Traditional Random / Informal Selection:</span>
                          <strong className="text-red-300">{evalResults.team_coverage_comparison.random_selection_average_coverage}% Coverage</strong>
                        </div>
                        <div className="w-full bg-slate-800 h-3 rounded-full overflow-hidden">
                          <div
                            className="bg-red-500 h-full rounded-full transition-all duration-700"
                            style={{ width: `${evalResults.team_coverage_comparison.random_selection_average_coverage}%` }}
                          ></div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

      </main>

      {/* ================= MODAL: REGISTER NEW STUDENT ================= */}
      {showNewStudentModal && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="glass-panel w-full max-w-lg p-6 rounded-2xl border border-slate-700 max-h-[90vh] overflow-y-auto">
            <h3 className="text-lg font-bold text-white mb-1">Register New Student Profile</h3>
            <p className="text-xs text-slate-400 mb-4">Add your skills and preferences to receive project and team recommendations.</p>

            <form
              onSubmit={async (e) => {
                e.preventDefault();
                const form = e.target;
                const payload = {
                  usn: form.usn.value.trim(),
                  name: form.name.value.trim(),
                  email: form.email.value.trim(),
                  department: "Information Science and Engineering",
                  semester: parseInt(form.semester.value) || 5,
                  preferred_role: form.preferred_role.value.trim(),
                  availability_hours_per_week: parseInt(form.availability.value) || 15,
                  technical_skills: form.skills.value.split(",").map(s => s.trim()).filter(Boolean),
                  interests: form.interests.value.split(",").map(i => i.trim()).filter(Boolean),
                  bio: form.bio.value.trim()
                };

                try {
                  const res = await fetch("/api/students", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                  });
                  const data = await res.json();
                  if (data.status === "success") {
                    showToast("Student profile successfully registered!");
                    setShowNewStudentModal(false);
                    fetchAllData();
                  } else {
                    showToast(data.message || "Failed to create profile", "error");
                  }
                } catch (err) {
                  showToast("Error saving student profile", "error");
                }
              }}
              className="space-y-3.5 text-xs"
            >
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 font-semibold mb-1">USN *</label>
                  <input name="usn" placeholder="1SJ24IS..." required className="w-full px-3 py-2 rounded-lg" />
                </div>
                <div>
                  <label className="block text-slate-400 font-semibold mb-1">Full Name *</label>
                  <input name="name" placeholder="Student Name" required className="w-full px-3 py-2 rounded-lg" />
                </div>
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">College Email *</label>
                <input name="email" type="email" placeholder="usn@sjcit.ac.in" required className="w-full px-3 py-2 rounded-lg" />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 font-semibold mb-1">Preferred Role</label>
                  <input name="preferred_role" placeholder="e.g. ML Engineer, UI/UX" className="w-full px-3 py-2 rounded-lg" />
                </div>
                <div>
                  <label className="block text-slate-400 font-semibold mb-1">Semester</label>
                  <input name="semester" type="number" defaultValue="5" className="w-full px-3 py-2 rounded-lg" />
                </div>
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Technical Skills (comma-separated)</label>
                <input name="skills" placeholder="Python, React, MySQL, Django, Docker..." className="w-full px-3 py-2 rounded-lg" />
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Areas of Interest (comma-separated)</label>
                <input name="interests" placeholder="AI, Web Development, Cloud, NLP..." className="w-full px-3 py-2 rounded-lg" />
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Weekly Availability (Hours)</label>
                <input name="availability" type="number" defaultValue="15" className="w-full px-3 py-2 rounded-lg" />
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Bio / Project Preferences</label>
                <textarea name="bio" rows="2" placeholder="Brief intro and project preferences..." className="w-full px-3 py-2 rounded-lg"></textarea>
              </div>

              <div className="pt-3 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowNewStudentModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-semibold"
                >
                  Save Profile
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ================= MODAL: CREATE NEW PROJECT ================= */}
      {showNewProjectModal && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="glass-panel w-full max-w-lg p-6 rounded-2xl border border-slate-700 max-h-[90vh] overflow-y-auto">
            <h3 className="text-lg font-bold text-white mb-1">Create New Academic Project</h3>
            <p className="text-xs text-slate-400 mb-4">Define requirements and target team size to run AI recommendations.</p>

            <form
              onSubmit={async (e) => {
                e.preventDefault();
                const form = e.target;
                const payload = {
                  title: form.title.value.trim(),
                  description: form.description.value.trim(),
                  domain: form.domain.value.trim(),
                  preferred_team_size: parseInt(form.team_size.value) || 4,
                  creator_id: parseInt(form.creator_id.value),
                  required_skills: form.skills.value.split(",").map(s => s.trim()).filter(Boolean)
                };

                try {
                  const res = await fetch("/api/projects", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                  });
                  const data = await res.json();
                  if (data.status === "success") {
                    showToast("Project created successfully!");
                    setShowNewProjectModal(false);
                    await fetchAllData();
                    setSelectedProjectId(data.project.id);
                    setActiveTab("recommendations");
                  } else {
                    showToast(data.message || "Failed to create project", "error");
                  }
                } catch (err) {
                  showToast("Error creating project", "error");
                }
              }}
              className="space-y-3.5 text-xs"
            >
              <div>
                <label className="block text-slate-400 font-semibold mb-1">Project Title *</label>
                <input name="title" placeholder="e.g. AI-Powered Healthcare Diagnostic Sorter" required className="w-full px-3 py-2 rounded-lg" />
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Domain / Category *</label>
                <input name="domain" placeholder="e.g. Artificial Intelligence, Cloud, IoT" required className="w-full px-3 py-2 rounded-lg" />
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Project Creator / Leader *</label>
                <select name="creator_id" required className="w-full px-3 py-2 rounded-lg">
                  {students.map(s => (
                    <option key={s.id} value={s.id}>{s.name} ({s.usn})</option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 font-semibold mb-1">Preferred Team Size</label>
                  <input name="team_size" type="number" defaultValue="4" min="2" max="6" className="w-full px-3 py-2 rounded-lg" />
                </div>
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Required Technical Skills (comma-separated)</label>
                <input name="skills" placeholder="Python, React, MySQL, Scikit-Learn..." required className="w-full px-3 py-2 rounded-lg" />
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Detailed Description *</label>
                <textarea name="description" rows="3" placeholder="Outline the objective, methodology, and expected outcomes..." required className="w-full px-3 py-2 rounded-lg"></textarea>
              </div>

              <div className="pt-3 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowNewProjectModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-semibold"
                >
                  Register Project
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Footer */}
      <footer className="mt-auto border-t border-slate-900 bg-slate-950/80 py-4 text-center text-xs text-slate-500">
        <p>
          AI-Powered Teammate Recommendation and Selection System &bull; BIS536 Mini Project
        </p>
        <p className="text-[11px] text-slate-600 mt-0.5">
          Department of Information Science and Engineering, S.J.C. Institute of Technology &bull; Guide: Dr. Ambika L G
        </p>
      </footer>
    </div>
  );
}

// Mount the React Application
const rootElement = document.getElementById("root");
const root = ReactDOM.createRoot(rootElement);
root.render(<App />);
