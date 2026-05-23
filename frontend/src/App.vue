<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";
import RadarChart from "./components/RadarChart.vue";
import interviewerPortrait from "./assets/interviewer_portrait.png";

const currentUser = ref(null);
const userSummary = ref({
  completed_sessions: 0,
  average_score: null,
  recent_learning_minutes: 0,
  question_practice_count: 0,
  recent_sessions: [],
  study_activities: [],
  active_session: null,
  active_voice_session: null,
  latest_focus: "",
  latest_role_label: "",
  latest_activity_at: "",
});
const growthInsights = ref({
  total_sessions: 0,
  trend_direction: "flat",
  trend_delta: null,
  dimension_average: {},
  top_weaknesses: [],
  recommended_resources: [],
  score_trend: [],
  practice_cadence: {},
  improvement: {},
  learning_quality: {},
  module_plan: {},
  recent_activity: [],
});
const trainingHistory = ref([]);
const selectedHistoryRecord = ref(null);
const lastFeedbackTasks = ref([]);
const historyBusy = ref(false);
const historyError = ref("");
const authReady = ref(false);
const authMode = ref("login");
const authForm = ref({ username: "", password: "", display_name: "" });
const authError = ref("");
const authBusy = ref(false);
const profileForm = ref({ display_name: "", bio: "", avatar: null, remove_avatar: false });
const profileBusy = ref(false);
const profileError = ref("");
const profileSaved = ref("");
const showProfilePanel = ref(false);
const profileFileInputRef = ref(null);
const avatarEditorSize = 220;
const avatarSourceUrl = ref("");
const avatarPreviewUrl = ref("");
const avatarPendingName = ref("");
const avatarNaturalSize = reactive({ width: 0, height: 0 });
const avatarCrop = reactive({ scale: 1, minScale: 1, x: 0, y: 0 });
const avatarDrag = reactive({ active: false, startX: 0, startY: 0, originX: 0, originY: 0 });
const currentPage = ref("home");
const availableRoles = ref([]);
const selectedRole = ref("backend");
const selectedTargetRole = ref("backend_developer");
const selectedFocusTopics = ref([]);
const customFocusTopic = ref("");
const jobDescriptionText = ref("");
const jobPlanBusy = ref(false);
const jobPlanError = ref("");
const jobTrainingPlan = ref(null);
const learningPlanReady = ref(false);
const showLearningPlanDialog = ref(false);
const learningPlanDialogMode = ref("preset");
const studyActivities = ref([]);
const studyActivityBusy = ref(false);
const studyActivityError = ref("");
const studyActivityForm = ref({ activity_type: "checkin", title: "", content: "", link_url: "" });
const STUDY_ACTIVITY_TYPES = [
  { id: "checkin", label: "学习打卡" },
  { id: "reflection", label: "普通分享" },
];
const resumeBusy = ref(false);
const resumeUploadBusy = ref(false);
const resumeError = ref("");
const resumeSaved = ref("");
const resumeFileInputRef = ref(null);
const selectedResumeTemplate = ref("classic");
const resumeEditMode = ref(true);
const resumeData = ref(createEmptyResumeData());
const resumeRawText = ref("");
const resumeUploadedFileName = ref("");
const showDetailedReport = ref(false);
const RESUME_TEMPLATES = [
  { id: "classic", label: "经典单栏" },
  { id: "compact", label: "紧凑技术" },
  { id: "timeline", label: "经历时间线" },
];
const selectedQuestionCount = ref(5);
const questionCountOptions = [1, 3, 5, 8, 10];
const CORE_TARGET_ROLES = [
  { id: "backend_developer", label: "后端开发工程师", backendRole: "python_backend", directions: ["REST APIs", "Django", "Authentication", "Caching", "Database Transactions", "System Design"] },
  { id: "frontend_developer", label: "前端开发工程师", backendRole: "frontend", directions: ["JavaScript", "TypeScript", "Vue", "React", "Web Performance", "Accessibility"] },
  { id: "fullstack_developer", label: "全栈开发工程师", backendRole: "frontend", directions: ["JavaScript", "TypeScript", "REST APIs", "Authentication", "Web Performance", "Database Design"] },
  { id: "java_developer", label: "Java 开发工程师", backendRole: "java", directions: ["JVM", "Concurrency", "Collections", "Spring", "MyBatis", "Microservices"] },
  { id: "python_backend_developer", label: "Python 后端工程师", backendRole: "python_backend", directions: ["Django", "FastAPI", "Async IO", "ORM", "Logging", "API Design"] },
  { id: "go_developer", label: "Go 后端工程师", backendRole: "go", directions: ["Goroutines", "Channels", "Context", "GC", "Microservices", "gRPC"] },
  { id: "cpp_developer", label: "C++ 开发工程师", backendRole: "cpp", directions: ["Memory Management", "STL", "Concurrency", "RAII", "Templates", "Performance"] },
  { id: "mobile_developer", label: "移动端开发工程师", backendRole: "java", directions: ["Android", "Lifecycle", "Networking", "Performance", "Storage", "Concurrency"] },
  { id: "embedded_engineer", label: "嵌入式软件工程师", backendRole: "embedded", directions: ["RTOS", "Memory Management", "Interrupts", "Drivers", "Communication Protocols", "Debugging"] },
  { id: "test_development_engineer", label: "测试开发工程师", backendRole: "python", directions: ["Python", "Automation Testing", "Unit Testing", "CI/CD", "Mocking", "Performance Testing"] },
  { id: "devops_engineer", label: "DevOps 工程师", backendRole: "python_backend", directions: ["Linux", "CI/CD", "Docker", "Kubernetes", "Monitoring", "Logging"] },
  { id: "sre_engineer", label: "SRE / 站点可靠性工程师", backendRole: "python_backend", directions: ["Monitoring", "Incident Response", "High Availability", "Load Balancing", "Capacity Planning", "Automation"] },
  { id: "data_engineer", label: "数据开发工程师", backendRole: "python", directions: ["SQL", "ETL", "Data Modeling", "Python", "Distributed Systems", "Scheduling"] },
  { id: "big_data_engineer", label: "大数据工程师", backendRole: "java", directions: ["Spark", "Kafka", "Hadoop", "Flink", "Distributed Storage", "Data Warehouse"] },
  { id: "data_analyst", label: "数据分析师", backendRole: "python", directions: ["SQL", "Python", "Statistics", "Visualization", "Experiment Analysis", "Business Metrics"] },
  { id: "ml_engineer", label: "机器学习工程师", backendRole: "llm_core_tech", directions: ["Machine Learning", "Feature Engineering", "Model Evaluation", "PyTorch", "MLOps", "Model Deployment"] },
  { id: "algorithm_engineer", label: "算法工程师", backendRole: "cs_fundamentals", directions: ["Dynamic Programming", "Graphs", "Sorting Algorithms", "Searching Algorithms", "Greedy Algorithms", "Big O Notation"] },
  { id: "llm_app_engineer", label: "大模型应用开发工程师", backendRole: "llm_core_tech", directions: ["Prompt Engineering", "RAG", "Embeddings", "Vector Database", "Agents", "LLM Evaluation"] },
  { id: "security_engineer", label: "网络安全工程师", backendRole: "cs_fundamentals", directions: ["HTTP/HTTPS", "Encryption", "Authentication", "Network Security", "Firewall", "Threat Modeling"] },
  { id: "database_kernel_engineer", label: "数据库内核工程师", backendRole: "cpp", directions: ["B-Trees", "Concurrency Control", "Transactions", "Storage Engine", "Query Optimization", "Memory Management"] },
];

function createEmptyResumeData() {
  return {
    basics: { name: "", phone: "", email: "", city: "", target: "", summary: "" },
    education: [{ school: "", degree: "", major: "", period: "", highlights: "" }],
    skills: { languages: "", frameworks: "", tools: "", databases: "", others: "" },
    projects: [{ name: "", role: "", period: "", tech: "", description: "", highlights: "" }],
    experience: [{ company: "", title: "", period: "", description: "", highlights: "" }],
    awards: "",
  };
}

function normalizeResumeData(data = {}) {
  const base = createEmptyResumeData();
  return {
    basics: { ...base.basics, ...(data.basics || {}) },
    education: Array.isArray(data.education) && data.education.length ? data.education : base.education,
    skills: { ...base.skills, ...(data.skills || {}) },
    projects: Array.isArray(data.projects) && data.projects.length ? data.projects : base.projects,
    experience: Array.isArray(data.experience) && data.experience.length ? data.experience : base.experience,
    awards: typeof data.awards === "string" ? data.awards : "",
  };
}

function hasResumeData(data = {}, rawText = "") {
  const normalized = normalizeResumeData(data);
  if (String(rawText || "").trim()) return true;
  if (Object.values(normalized.basics).some((value) => String(value || "").trim())) return true;
  if (Object.values(normalized.skills).some((value) => String(value || "").trim())) return true;
  if (String(normalized.awards || "").trim()) return true;
  return ["education", "projects", "experience"].some((section) =>
    (normalized[section] || []).some((item) => Object.values(item || {}).some((value) => String(value || "").trim()))
  );
}
const activeRoleLabel = ref("后端开发工程师");
const practiceDirection = ref("");
const practiceQuestionCount = ref(5);
const practiceQuestions = ref([]);
const practiceAnswers = ref({});
const practiceRevealed = ref({});
const practiceSourceSession = ref(null);
const practiceTrainingPlan = ref([]);
const practiceEvaluations = ref({});
const practiceEvaluationBusy = ref({});
const practiceRole = ref("");
const practiceBusy = ref(false);
const practiceError = ref("");
const questionBankQuestions = ref([]);
const questionBankRecords = ref({});
const questionBankAnswers = ref({});
const questionBankRevealed = ref({});
const questionBankBusy = ref(false);
const questionBankError = ref("");
const questionBankRole = ref("");
const questionBankRoleLabel = ref("");
const questionBankTopics = ref([]);
const questionBankProgress = ref({ total: 0, attempted: 0, evaluated: 0, average_score: null });
const questionBankEvaluationBusy = ref({});
const lastCompletedSessionId = ref("");

const sessionId = ref("");
const currentKeyword = ref("");
const messages = ref([]);
const inputText = ref("");
const currentReport = ref(null);
const finalReport = ref(null);
const interviewProgress = ref({
  current_question_number: 0,
  planned_questions: 5,
  completed_questions: 0,
  current_turn: 0,
  max_turns: 2,
  remaining_questions: 5,
});
const statusText = ref("准备连接后端...");
const busy = ref(false);
const voiceBusy = ref(false);
const interviewPendingAction = ref("");
const interviewStarted = ref(false);
const directionSwitchReady = ref(false);
const collectionCount = ref(0);
const messageListRef = ref(null);
const messageScrollbarRef = ref(null);
const messageScrollValue = ref(0);
const messageScrollMax = ref(0);
const messageListClientHeight = ref(0);
const messageListScrollHeight = ref(0);
const isDraggingScrollbar = ref(false);
const dragStartY = ref(0);
const dragStartScroll = ref(0);

// --- 高频弱项文本滚动 ---
const weaknessScrollEl = ref(null);
const weaknessScrollbarRef = ref(null);
const weaknessScrollValue = ref(0);
const weaknessScrollMax = ref(0);
const weaknessScrollClientHeight = ref(0);
const weaknessScrollScrollHeight = ref(0);
const isDraggingWeakness = ref(false);
const weaknessDragStartY = ref(0);
const weaknessDragStartScroll = ref(0);

// --- 侧边栏当前成长重点滚动 ---
const sidebarFocusScrollEl = ref(null);
const sidebarFocusScrollbarRef = ref(null);
const sidebarFocusScrollValue = ref(0);
const sidebarFocusScrollMax = ref(0);
const sidebarFocusScrollClientHeight = ref(0);
const sidebarFocusScrollScrollHeight = ref(0);
const isDraggingSidebarFocus = ref(false);
const sidebarFocusDragStartY = ref(0);
const sidebarFocusDragStartScroll = ref(0);

const mediaRecorderRef = ref(null);
const mediaStreamRef = ref(null);
const recordedChunksRef = ref([]);
const speechRecognitionRef = ref(null);
const speechRecognitionStopRequested = ref(false);
const speechRecognitionSuppressSubmit = ref(false);
const browserSpeechSupported = ref(false);
const voiceTranscriptDraft = ref("");
const voiceTranscriptSubmitting = ref(false);
const voiceRecordingStartedAt = ref(0);
const voiceAnalysisNow = ref(Date.now());
const voiceAnalysisTimerRef = ref(null);
const lastVoiceAnswerDuration = ref(0);
const voicePracticeStarted = ref(false);
const voicePracticeRole = ref("");
const voicePracticeRoleLabel = ref("");
const voicePracticeQuestion = ref(null);
const voicePracticeMessages = ref([]);
const voicePracticeEvaluation = ref(null);
const voiceSessionId = ref("");
const voiceCurrentKeyword = ref("");
const voiceActiveRoleLabel = ref("语音面试");
const voiceCurrentReport = ref(null);
const voiceFinalReport = ref(null);
const voiceLastFeedbackTasks = ref([]);
const voiceInterviewProgress = ref({
  current_question_number: 0,
  planned_questions: 5,
  completed_questions: 0,
  current_turn: 0,
  max_turns: 2,
  remaining_questions: 5,
});
const showTranscriptEditDialog = ref(false);
const transcriptEditText = ref("");
const transcriptEditCallback = ref(null);
const isRecording = ref(false);
const voiceSupported = ref(false);
const ttsSupported = ref(false);
const ttsEnabled = ref(false);
const speechVoices = ref([]);

// --- 仿生人视频相关 ---
const videoEnabled = ref(false);
const interviewerVideoUrl = ref("");
const isGeneratingVideo = ref(false);
const videoGenerationStatus = ref("idle");
const videoPollingTimer = ref(null);
const pendingVideoId = ref("");
const activeAudioEl = ref(null);
const activeSpeechRequestController = ref(null);
const speechPlaybackVersion = ref(0);
const videoErrorMessage = ref("");
const popupVideoUrl = ref("");
const currentlyPlayingVideoUrl = ref("");
const videoPanelTop = ref(120);
const videoPanelLeft = ref(typeof window !== "undefined" ? window.innerWidth - 400 - 20 : 700);
const videoPanelDragging = ref(false);
const videoPanelDragOffset = ref({ x: 0, y: 0 });
const suppressNextImmersiveAutoListen = ref(false);
const lastSpokenMessage = ref({ key: "", at: 0 });

const profileName = computed(() => currentUser.value?.display_name || currentUser.value?.username || "学习者");
const profileInitial = computed(() => profileName.value.trim().charAt(0).toUpperCase() || "你");
const profileAvatarDisplayUrl = computed(() => {
  if (profileForm.value.remove_avatar) return "";
  return avatarPreviewUrl.value || currentUser.value?.avatar_url || "";
});
const avatarDisplayWidth = computed(() => avatarNaturalSize.width * avatarCrop.scale);
const avatarDisplayHeight = computed(() => avatarNaturalSize.height * avatarCrop.scale);
const isLoggedIn = computed(() => Boolean(currentUser.value));
const isHomePage = computed(() => currentPage.value === "home");
const isInterviewPage = computed(() => currentPage.value === "interview");
const isImmersivePage = computed(() => currentPage.value === "immersive");
const isFeedbackPage = computed(() => currentPage.value === "feedback");
const isGrowthPage = computed(() => currentPage.value === "growth");
const isPracticePage = computed(() => currentPage.value === "practice");
const isQuestionBankPage = computed(() => currentPage.value === "bank");
const isResumePage = computed(() => currentPage.value === "resume");
const isFeedbackDetailMode = computed(() => Boolean(currentReport.value || finalReport.value));
const feedbackSourceSessionId = computed(() => selectedHistoryRecord.value?.session_id || lastCompletedSessionId.value || "");
const hasActiveSession = computed(() => Boolean(userSummary.value?.active_session?.session?.session_id));
const recentSessions = computed(() => userSummary.value?.recent_sessions || []);
const homeStudyActivities = computed(() => {
  const localItems = Array.isArray(studyActivities.value) ? studyActivities.value : [];
  if (localItems.length) return localItems;
  return userSummary.value?.study_activities || [];
});
const averageScoreText = computed(() => (userSummary.value?.average_score ?? "--"));
const completedSessionsText = computed(() => userSummary.value?.completed_sessions ?? 0);
const latestFocusText = computed(() => currentKeyword.value || userSummary.value?.latest_focus || "等待开始新的训练");
const activeSessionText = computed(() => {
  if (!hasActiveSession.value) return "当前没有进行中的面试，可以开始一轮新的模拟训练。";
  const activeSession = userSummary.value.active_session;
  const roleLabel = activeSession?.role_label || activeRoleLabel.value;
  const keyword = activeSession?.keyword || "当前方向";
  return `你有一场进行中的 ${roleLabel} 训练，当前方向是 ${keyword}。`;
});
const latestActivityText = computed(() => {
  const latestActivity = homeStudyActivities.value[0];
  const value = latestActivity?.created_at || userSummary.value?.latest_activity_at;
  if (!value) return "还没有发布博客。";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "最近有新的学习动态。";
  return `最近一次动态：${date.toLocaleString("zh-CN", {
    month: "numeric",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  })}`;
});
const recentLearningTimeText = computed(() => {
  const minutes = Math.max(0, Number(userSummary.value?.recent_learning_minutes || 0));
  if (!Number.isFinite(minutes) || minutes <= 0) return "最近 7 天暂无记录";
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  if (hours && rest) return `最近 7 天 ${hours} 小时 ${rest} 分钟`;
  if (hours) return `最近 7 天 ${hours} 小时`;
  return `最近 7 天 ${rest} 分钟`;
});
const canSend = computed(
  () => interviewStarted.value && !busy.value && !voiceBusy.value && inputText.value.trim()
);
const authTitle = computed(() => (authMode.value === "login" ? "欢迎回来" : "创建你的账号"));
const authActionText = computed(() => (authMode.value === "login" ? "登录" : "注册并进入"));
const interviewStatus = computed(() => {
  if (busy.value) return "AI 正在整理下一步交流方向";
  if (interviewStarted.value) return "模拟面试进行中";
  return "准备开始一场新的模拟面试";
});
const interviewerThinkingText = computed(() => {
  const textMap = {
    start: "面试官正在准备第一题",
    restart: "面试官正在重新整理题单",
    message: "面试官正在分析你的回答",
    next: "面试官正在准备下一题",
    end: "面试官正在生成总结",
  };
  return textMap[interviewPendingAction.value] || "面试官正在思考";
});
const showInterviewerThinking = computed(() => {
  return isInterviewPage.value && busy.value && Boolean(interviewPendingAction.value);
});
const latestAssistantMessage = computed(() => {
  const sourceMessages = isImmersivePage.value ? voicePracticeMessages.value : messages.value;
  const item = [...sourceMessages].reverse().find((message) => message.role === "assistant");
  return item?.content || "进入语音面试后，系统会连续追问并生成模拟面试记录，同时分析口语表达。";
});
const immersiveActionText = computed(() => {
  if (!voicePracticeStarted.value) return "点击开始";
  if (isRecording.value) return "结束分析";
  if (voiceBusy.value) return "识别中";
  if (busy.value) return "思考中";
  return "开始口述";
});
const immersiveModeLabel = computed(() => {
  if (!voicePracticeStarted.value) return "待开始";
  if (isRecording.value) return "正在采集语音表现";
  if (busy.value || voiceBusy.value) return "分析与回应生成中";
  return "全语音模拟面试";
});
const rightPanelTitle = computed(() => (finalReport.value ? "综合表现" : "过程观察"));
const messageCount = computed(() => messages.value.length);
const assistantMessageCount = computed(() => messages.value.filter((item) => item.role === "assistant").length);
const progressValue = computed(() => {
  const total = interviewProgress.value?.planned_questions || 5;
  const completed = interviewProgress.value?.completed_questions || 0;
  const current = interviewStarted.value ? Math.max(interviewProgress.value?.current_question_number || 1, 1) : 0;
  if (!interviewStarted.value) return 0;
  return Math.min(100, Math.round(((Math.max(current - 1, completed) + (interviewProgress.value?.current_turn || 0) / Math.max(interviewProgress.value?.max_turns || 2, 1)) / total) * 100));
});
const questionProgressText = computed(() => {
  const total = interviewProgress.value?.planned_questions || 5;
  const current = interviewStarted.value ? interviewProgress.value?.current_question_number || 1 : 0;
  return interviewStarted.value ? `第 ${current} / ${total} 题` : `共 ${total} 题`;
});
const turnProgressText = computed(() => {
  const currentTurn = interviewProgress.value?.current_turn || 0;
  const maxTurns = interviewProgress.value?.max_turns || 2;
  return interviewStarted.value ? `当前题第 ${Math.min(currentTurn + 1, maxTurns)} 轮 / 最多 ${maxTurns} 轮` : `每题最多 ${maxTurns} 轮`;
});
const questionProgressItems = computed(() => {
  const total = interviewProgress.value?.planned_questions || 5;
  const current = interviewProgress.value?.current_question_number || 0;
  const completed = interviewProgress.value?.completed_questions || 0;
  return Array.from({ length: total }, (_, index) => {
    const number = index + 1;
    return {
      number,
      state: number <= completed ? "done" : number === current ? "current" : "pending",
    };
  });
});
const latestUserSpeechText = computed(() => {
  const draft = voiceTranscriptDraft.value.trim();
  if (draft) return draft;
  const sourceMessages = isImmersivePage.value ? voicePracticeMessages.value : messages.value;
  const latestUserMessage = [...sourceMessages].reverse().find((message) => message.role === "user");
  return latestUserMessage?.content || inputText.value || "";
});
const voiceAnalysisDuration = computed(() => {
  if (isRecording.value && voiceRecordingStartedAt.value) {
    return Math.max(1, Math.round((voiceAnalysisNow.value - voiceRecordingStartedAt.value) / 1000));
  }
  if (lastVoiceAnswerDuration.value) return lastVoiceAnswerDuration.value;
  const textLength = latestUserSpeechText.value.replace(/\s+/g, "").length;
  return textLength ? Math.max(8, Math.round(textLength / 3.2)) : 0;
});
const voiceFillerCount = computed(() => {
  const matches = latestUserSpeechText.value.match(/嗯|呃|啊|然后|就是|这个|那个|其实|怎么说/g);
  return matches ? matches.length : 0;
});
const voiceSpeechRate = computed(() => {
  const chars = latestUserSpeechText.value.replace(/\s+/g, "").length;
  const seconds = voiceAnalysisDuration.value;
  if (!chars || !seconds) return null;
  return Math.round((chars / seconds) * 60);
});
const voiceStructureScore = computed(() => {
  const text = latestUserSpeechText.value;
  if (!text.trim()) return null;
  let score = 54;
  if (/首先|第一|其次|第二|然后|最后|总结/.test(text)) score += 18;
  if (/因为|所以|原因|本质|机制|原理/.test(text)) score += 12;
  if (/例如|比如|场景|项目|实践|案例/.test(text)) score += 10;
  if (text.replace(/\s+/g, "").length >= 80) score += 6;
  return Math.min(96, score);
});
const voiceFluencyScore = computed(() => {
  const textLength = latestUserSpeechText.value.replace(/\s+/g, "").length;
  if (!textLength) return null;
  const rate = voiceSpeechRate.value || 0;
  const fillerPenalty = Math.min(30, voiceFillerCount.value * 4);
  const pacePenalty = rate && (rate < 90 || rate > 260) ? 10 : 0;
  return Math.max(45, Math.min(96, 88 - fillerPenalty - pacePenalty));
});
const voiceEmotionScore = computed(() => {
  const text = latestUserSpeechText.value;
  if (!text.trim()) return null;
  const uncertaintyCount = (text.match(/可能|大概|应该|不太确定|不知道|不会|额/g) || []).length;
  const fillerPenalty = Math.min(18, voiceFillerCount.value * 3);
  return Math.max(42, Math.min(95, 86 - uncertaintyCount * 6 - fillerPenalty));
});
const voiceAnalysisCards = computed(() => [
  {
    label: "情绪稳定",
    value: voiceEmotionScore.value == null ? "--" : voiceEmotionScore.value,
    note: voiceEmotionScore.value == null ? "等待口述样本" : "基于转写中的犹豫词与不确定表达估算",
  },
  {
    label: "流畅度",
    value: voiceFluencyScore.value == null ? "--" : voiceFluencyScore.value,
    note: voiceFluencyScore.value == null ? "等待口述样本" : `口头填充 ${voiceFillerCount.value} 次`,
  },
  {
    label: "语速",
    value: voiceSpeechRate.value == null ? "--" : `${voiceSpeechRate.value}`,
    note: voiceSpeechRate.value == null ? "字/分钟" : "字/分钟",
  },
  {
    label: "结构完整",
    value: voiceStructureScore.value == null ? "--" : voiceStructureScore.value,
    note: voiceStructureScore.value == null ? "等待回答" : "定义、原因、例子、总结信号",
  },
]);
const voiceCoachingTips = computed(() => {
  if (!latestUserSpeechText.value.trim()) {
    return ["先用一句话给结论，再分两点展开。", "回答时尽量减少“嗯、就是、然后”的连续填充。", "关键概念讲完后补一个工程场景。"];
  }
  const tips = [];
  if ((voiceFluencyScore.value || 0) < 75) tips.push("流畅度偏弱，下一次先停半秒想结构，再开始口述。");
  if ((voiceStructureScore.value || 0) < 75) tips.push("结构还不够明显，建议按“定义-机制-例子-风险”组织。");
  if ((voiceEmotionScore.value || 0) < 75) tips.push("不确定表达偏多，先给确定结论，再补充边界条件。");
  if (!tips.length) tips.push("这次口述稳定，可以继续强化工程取舍和追问应对。");
  return tips.slice(0, 3);
});
function buildVoiceDeliveryMetrics() {
  return {
    duration_seconds: voiceAnalysisDuration.value || 0,
    speech_rate_chars_per_minute: voiceSpeechRate.value || null,
    filler_count: voiceFillerCount.value || 0,
    fluency_score: voiceFluencyScore.value,
    structure_score: voiceStructureScore.value,
    emotion_stability_score: voiceEmotionScore.value,
  };
}
const selectedRoleMeta = computed(
  () => availableRoles.value.find((item) => item.id === selectedRole.value) || null
);
const selectedTargetRoleMeta = computed(
  () => CORE_TARGET_ROLES.find((item) => item.id === selectedTargetRole.value) || CORE_TARGET_ROLES[0]
);
const effectiveInterviewRoleId = computed(() => {
  const backendRole = selectedTargetRoleMeta.value?.backendRole;
  if (availableRoles.value.some((role) => role.id === selectedRole.value)) return selectedRole.value;
  if (backendRole && (!availableRoles.value.length || availableRoles.value.some((role) => role.id === backendRole))) {
    return backendRole;
  }
  return availableRoles.value[0]?.id || backendRole || "cs_fundamentals";
});
const selectedRoleTopics = computed(() => selectedRoleMeta.value?.topics || []);
const roleRecommendedDirections = computed(() => {
  const available = selectedRoleTopics.value;
  return selectedTargetRoleMeta.value.directions.map((direction) => {
    const matched = available.find((topic) => topic.toLowerCase() === direction.toLowerCase());
    return matched || direction;
  });
});
const roleTrainingDirections = computed(() => {
  const merged = [...roleRecommendedDirections.value, ...selectedFocusTopics.value]
    .map((item) => String(item || "").trim())
    .filter(Boolean);
  return [...new Set(merged)].slice(0, 12);
});
const resumeProjectList = computed(() => (resumeData.value.projects || []).filter((item) => Object.values(item || {}).some(Boolean)));
const resumeExperienceList = computed(() => (resumeData.value.experience || []).filter((item) => Object.values(item || {}).some(Boolean)));
const resumeEducationList = computed(() => (resumeData.value.education || []).filter((item) => Object.values(item || {}).some(Boolean)));
const resumeSkillGroups = computed(() => [
  { label: "语言", value: resumeData.value.skills?.languages || "" },
  { label: "框架", value: resumeData.value.skills?.frameworks || "" },
  { label: "工具", value: resumeData.value.skills?.tools || "" },
  { label: "数据库", value: resumeData.value.skills?.databases || "" },
  { label: "其他", value: resumeData.value.skills?.others || "" },
].filter((item) => item.value.trim()));
const hasResumeContent = computed(() => hasResumeData(resumeData.value, resumeRawText.value));
const resumeContextText = computed(() => {
  const basics = resumeData.value.basics || {};
  const parts = [
    basics.target && `求职目标：${basics.target}`,
    basics.summary && `个人总结：${basics.summary}`,
    resumeSkillGroups.value.length && `技能：${resumeSkillGroups.value.map((item) => `${item.label} ${item.value}`).join("；")}`,
    ...resumeProjectList.value.slice(0, 3).map((item) => `项目：${item.name || "项目"} ${item.tech || ""} ${item.description || ""} ${item.highlights || ""}`),
    ...resumeExperienceList.value.slice(0, 2).map((item) => `经历：${item.company || ""} ${item.title || ""} ${item.description || ""} ${item.highlights || ""}`),
    resumeRawText.value && `上传简历：${resumeRawText.value.slice(0, 1500)}`,
  ];
  return parts.filter(Boolean).join("\n").slice(0, 3000);
});
const supplementalFocusOptions = computed(() => {
  const base = [
    "C++",
    "Linux",
    "MySQL",
    "Redis",
    "多线程",
    "网络编程",
    "项目难点",
    "系统设计",
    "Docker",
    "Kubernetes",
    "算法基础",
    "性能优化",
  ];
  const selected = new Set(roleTrainingDirections.value.map((item) => item.toLowerCase()));
  return [...base, ...selectedRoleTopics.value]
    .map((item) => String(item || "").trim())
    .filter(Boolean)
    .filter((item, index, list) => list.findIndex((other) => other.toLowerCase() === item.toLowerCase()) === index)
    .filter((item) => !selected.has(item.toLowerCase()))
    .slice(0, 14);
});
const voicePracticeRoleText = computed(() => voicePracticeRoleLabel.value || voiceActiveRoleLabel.value || selectedRoleMeta.value?.label);
const voicePracticeTopicText = computed(
  () => voiceCurrentKeyword.value || voicePracticeQuestion.value?.topic || voicePracticeQuestion.value?.category_label || selectedRoleMeta.value?.label || "准备开始"
);
const voicePracticeProgressText = computed(() => {
  if (!voicePracticeStarted.value) return "完整语音面试";
  const total = voiceInterviewProgress.value?.planned_questions || selectedQuestionCount.value;
  const current = voiceInterviewProgress.value?.current_question_number || 1;
  const currentTurn = voiceInterviewProgress.value?.current_turn || 0;
  const maxTurns = voiceInterviewProgress.value?.max_turns || 2;
  return `第 ${current} / ${total} 题 · 当前题第 ${Math.min(currentTurn + 1, maxTurns)} 轮 / 最多 ${maxTurns} 轮`;
});
const voicePracticeScoreText = computed(() => {
  const score = voiceCurrentReport.value?.score_total ?? voicePracticeEvaluation.value?.score_total;
  if (score == null) return voicePracticeStarted.value ? "进行中" : "未开始";
  return `${Math.round(score)} 分`;
});
const recentPractice = computed(() => currentKeyword.value || userSummary.value?.latest_focus || activeRoleLabel.value);
const recentScore = computed(() => currentReport.value?.score_total ?? userSummary.value?.average_score ?? "--");
const recentWeakness = computed(
  () => currentReport.value?.weakness || "最近还没有新的题目反馈，建议优先关注最近一次练习方向里的关键概念和例子。"
);
const recentSuggestion = computed(() => {
  if (currentReport.value?.suggestion) return currentReport.value.suggestion;
  if (hasActiveSession.value) return "先把正在进行中的这场面试完成，再根据薄弱点补一个定义和一个实例。";
  return "建议优先开始一轮新的模拟面试，再根据结果决定下一步补强内容。";
});
const growthSummary = computed(() => {
  if (growthInsights.value?.total_sessions) {
    const directionText =
      growthInsights.value.trend_direction === "up"
        ? `较起点提升 ${growthInsights.value.trend_delta ?? 0} 分`
        : growthInsights.value.trend_direction === "down"
          ? `较起点下降 ${Math.abs(growthInsights.value.trend_delta ?? 0)} 分`
          : "整体保持稳定";
    return `最近 ${growthInsights.value.total_sessions} 场已归档训练中，综合趋势${directionText}。建议围绕高频弱项持续做“定义-原理-场景”三段式训练。`;
  }
  if (finalReport.value?.path) return finalReport.value.path;
  if (currentReport.value?.suggestion) return currentReport.value.suggestion;
  if (userSummary.value?.average_score != null) {
    return `你已经完成 ${completedSessionsText.value} 场训练，平均分 ${averageScoreText.value}，接下来可以围绕最近方向继续稳定输出。`;
  }
  return "当你连续完成几轮模拟面试后，这里会开始总结你的成长趋势与下一步突破建议。";
});
const growthTrendPoints = computed(() => growthInsights.value?.score_trend || []);
const growthTopWeaknesses = computed(() => growthInsights.value?.top_weaknesses || []);
const growthResources = computed(() => growthInsights.value?.recommended_resources || []);
const growthCadence = computed(() => growthInsights.value?.practice_cadence || {});
const growthImprovement = computed(() => growthInsights.value?.improvement || {});
const growthQuality = computed(() => growthInsights.value?.learning_quality || {});
const growthModulePlan = computed(() => growthInsights.value?.module_plan || {});
const growthRecentActivity = computed(() => growthInsights.value?.recent_activity || []);
const practiceRecentRecords = computed(() => trainingHistory.value.slice(0, 6));
const practiceDirectionOptions = computed(() => {
  const candidates = [
    ...roleTrainingDirections.value,
    growthModulePlan.value?.target,
    ...growthTopWeaknesses.value,
    currentKeyword.value,
    userSummary.value?.latest_focus,
    ...selectedRoleTopics.value.slice(0, 10),
  ];
  return [...new Set(candidates.map((item) => String(item || "").trim()).filter(Boolean))].slice(0, 12);
});
const growthDashboardStats = computed(() => [
  {
    label: "本周训练",
    value: `${growthCadence.value.days_trained_7 ?? 0}/7 天`,
    note: growthCadence.value.label || "训练节奏待建立",
    tone: (growthCadence.value.days_trained_7 ?? 0) >= 3 ? "good" : "watch",
  },
  {
    label: "连续训练",
    value: `${growthCadence.value.current_streak ?? 0} 天`,
    note: `近 14 天训练 ${growthCadence.value.days_trained_14 ?? 0} 天`,
    tone: (growthCadence.value.current_streak ?? 0) >= 3 ? "good" : "watch",
  },
  {
    label: "近期改进",
    value: growthImprovement.value.delta == null ? "--" : `${growthImprovement.value.delta > 0 ? "+" : ""}${growthImprovement.value.delta}`,
    note: growthImprovement.value.label || "需要更多训练样本",
    tone: (growthImprovement.value.delta ?? 0) >= 3 ? "good" : (growthImprovement.value.delta ?? 0) <= -3 ? "risk" : "watch",
  },
  {
    label: "学习质量",
    value: growthQuality.value.average_score ?? "--",
    note: `${growthQuality.value.label || "缺少有效样本"} · 完成度 ${growthQuality.value.average_completion ?? 0}%`,
    tone: (growthQuality.value.average_score ?? 0) >= 80 ? "good" : "watch",
  },
]);
const growthScoreBars = computed(() =>
  growthRecentActivity.value.length
    ? growthRecentActivity.value.slice().reverse().map((item, index) => ({
        ...item,
        label: `第 ${index + 1} 场`,
        scoreValue: safeNumber(item.score) ?? 0,
      }))
    : growthTrendPoints.value.map((item, index) => ({
        ...item,
        label: `第 ${index + 1} 场`,
        module: item.keyword || item.role_label || "训练",
        scoreValue: safeNumber(item.score) ?? 0,
        completion_rate: 100,
        quality_label: "已完成",
      }))
);
const growthPlanMilestones = computed(() => [
  {
    title: "今天",
    text: `补齐「${growthModulePlan.value.target || "核心基础模块"}」的定义、原理和常见错误。`,
  },
  {
    title: "本周",
    text: `完成 3 次专项训练，目标训练天数达到 ${Math.max(3, growthCadence.value.days_trained_7 || 0)} 天以上。`,
  },
  {
    title: "下次复盘",
    text: `观察分数是否提升 ${growthImprovement.value.delta == null || growthImprovement.value.delta < 3 ? "3" : "2"} 分，并重点看最低维度是否改善。`,
  },
]);
const growthDimensionList = computed(() => {
  const dimensions = growthInsights.value?.dimension_average || {};
  return [
    { key: "correctness", label: "正确性", value: dimensions.correctness },
    { key: "completeness", label: "完整性", value: dimensions.completeness },
    { key: "clarity", label: "表达清晰度", value: dimensions.clarity },
    { key: "logic_score", label: "逻辑表达", value: dimensions.logic_score },
    { key: "communication_score", label: "沟通能力", value: dimensions.communication_score },
    { key: "knowledge_score", label: "知识深度", value: dimensions.knowledge_score },
    { key: "role_fit", label: "岗位匹配度", value: dimensions.role_fit },
  ];
});

const growthRadarData = computed(() => {
  const raw = growthInsights.value?.dimension_average || {};
  return [
    raw.correctness != null ? (raw.correctness / 60) * 100 : 0,
    raw.completeness != null ? (raw.completeness / 25) * 100 : 0,
    raw.clarity != null ? (raw.clarity / 10) * 100 : 0,
    raw.logic_score != null ? raw.logic_score : 0,
    raw.communication_score != null ? raw.communication_score : 0,
    raw.knowledge_score != null ? raw.knowledge_score : 0,
  ];
});

const FEEDBACK_DIMENSIONS = [
  { key: "correctness", label: "正确性", max: 60 },
  { key: "completeness", label: "完整性", max: 25 },
  { key: "clarity", label: "表达清晰度", max: 10 },
  { key: "logic_score", label: "逻辑表达", max: 100 },
  { key: "communication_score", label: "沟通能力", max: 100 },
  { key: "knowledge_score", label: "知识深度", max: 100 },
  { key: "role_fit", label: "岗位匹配度", max: 5 },
];

const INTERVIEW_SIGNAL_LABELS = ["知识基础", "表达结构", "方向命中", "工程取舍", "亮点创新", "风险控制"];

const practiceScoreSummary = computed(() => {
  const total = practiceQuestions.value.length;
  const answered = practiceQuestions.value.filter((question) =>
    String(practiceAnswers.value[question.id] || "").trim()
  ).length;
  const evaluated = practiceQuestions.value
    .map((question) => practiceEvaluations.value[question.id])
    .filter((item) => safeNumber(item?.score_total) != null);
  const scores = evaluated.map((item) => safeNumber(item.score_total)).filter((item) => item != null);
  const average = scores.length ? Math.round(scores.reduce((sum, value) => sum + value, 0) / scores.length) : null;
  const tone = average == null ? "watch" : average >= 85 ? "strong" : average >= 70 ? "good" : average >= 60 ? "watch" : "risk";
  const grade =
    average == null
      ? "待评分"
      : average >= 85
        ? "掌握较好"
        : average >= 70
          ? "基本达标"
          : average >= 60
            ? "需要补强"
            : "重点重练";
  const dimensionRows = FEEDBACK_DIMENSIONS.map((dimension) => {
    const values = evaluated
      .map((item) => safeNumber(item?.[dimension.key]))
      .filter((value) => value != null)
      .map((value) => Math.max(0, Math.min(100, (value / dimension.max) * 100)));
    if (!values.length) return null;
    const percent = Math.round(values.reduce((sum, value) => sum + value, 0) / values.length);
    return {
      key: dimension.key,
      label: dimension.label,
      percent,
      raw: Math.round((percent / 100) * dimension.max),
      max: dimension.max,
    };
  }).filter(Boolean);
  const weakestDimension = [...dimensionRows].sort((a, b) => a.percent - b.percent)[0] || null;
  const weakestEvaluation = [...evaluated]
    .sort((a, b) => (safeNumber(a.score_total) ?? 101) - (safeNumber(b.score_total) ?? 101))[0];
  const nextAction =
    normalizeList(weakestEvaluation?.action_items, 1)[0] ||
    cleanupReportText(weakestEvaluation?.suggestion) ||
    (weakestDimension ? `优先补强${weakestDimension.label}，下一题按“结论-原理-场景-边界”重答一遍。` : "先完成至少一道题的答案评价。");

  return {
    total,
    answered,
    evaluated: evaluated.length,
    average,
    scoreText: average == null ? "--" : average,
    grade,
    tone,
    completionRate: total ? Math.round((answered / total) * 100) : 0,
    evaluationRate: total ? Math.round((evaluated.length / total) * 100) : 0,
    weakestDimension,
    nextAction,
    dimensionRows,
  };
});

const questionBankProgressSummary = computed(() => {
  const total = questionBankProgress.value.total || questionBankQuestions.value.length || 0;
  const attempted = questionBankProgress.value.attempted || 0;
  const evaluated = questionBankProgress.value.evaluated || 0;
  const average = questionBankProgress.value.average_score;
  return {
    total,
    attempted,
    evaluated,
    averageText: average == null ? "--" : Math.round(average),
    attemptedRate: total ? Math.round((attempted / total) * 100) : 0,
    evaluatedRate: total ? Math.round((evaluated / total) * 100) : 0,
  };
});

function safeNumber(value) {
  const numeric = Number(value);
  return Number.isFinite(numeric) ? numeric : null;
}

function averageNumbers(values) {
  const numbers = values.map((value) => safeNumber(value)).filter((value) => value != null);
  if (!numbers.length) return null;
  return numbers.reduce((sum, value) => sum + value, 0) / numbers.length;
}

function wait(ms) {
  return new Promise((resolve) => window.setTimeout(resolve, ms));
}

function scoreStatus(percent) {
  if (percent >= 85) return { label: "优势", tone: "strong" };
  if (percent >= 70) return { label: "稳定", tone: "good" };
  if (percent >= 60) return { label: "待加强", tone: "watch" };
  return { label: "优先补强", tone: "risk" };
}

function cleanupReportText(text) {
  return String(text || "")
    .replace(/\*\*/g, "")
    .replace(/[\t\r]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function formatHistoryDate(value) {
  if (!value) return "时间未记录";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "时间未记录";
  return date.toLocaleString("zh-CN", {
    month: "numeric",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function reportTextItems(text, limit = 5) {
  const clean = cleanupReportText(text);
  if (!clean) return [];
  const segmented = clean
    .replace(/([。！？；;])\s*/g, "$1\n")
    .replace(/\s*(\d+[.、]\s*)/g, "\n$1");
  return segmented
    .split(/\n+/)
    .map((item) => item.replace(/^\d+[.、]\s*/, "").trim())
    .filter(Boolean)
    .slice(0, limit);
}

function normalizeList(value, limit = 5) {
  if (Array.isArray(value)) {
    return value
      .map((item) => (typeof item === "string" ? cleanupReportText(item) : item))
      .filter(Boolean)
      .slice(0, limit);
  }
  return reportTextItems(value, limit);
}

const feedbackScore = computed(() => safeNumber(finalReport.value?.total_score ?? currentReport.value?.score_total));
const feedbackScoreText = computed(() => (feedbackScore.value == null ? "--" : Math.round(feedbackScore.value)));
const feedbackGrade = computed(() => {
  const score = feedbackScore.value;
  if (score == null) return { label: "待评估", tone: "watch" };
  if (score >= 85) return { label: "表现优秀", tone: "strong" };
  if (score >= 75) return { label: "整体良好", tone: "good" };
  if (score >= 60) return { label: "仍需补强", tone: "watch" };
  return { label: "重点训练", tone: "risk" };
});

const feedbackSummaryLine = computed(() => {
  const candidates = [
    finalReport.value?.headline,
    currentReport.value?.summary,
    finalReport.value?.strengths,
    finalReport.value?.weaknesses,
    currentReport.value?.suggestion,
    currentReport.value?.weakness,
  ];
  for (const item of candidates) {
    const first = reportTextItems(item, 1)[0];
    if (first) return first;
  }
  return "完成面试后，这里会自动提炼本轮表现和下一步训练重点。";
});

const rawFeedbackDimensionRows = computed(() =>
  FEEDBACK_DIMENSIONS.map((dimension) => {
    const value = safeNumber(currentReport.value?.[dimension.key]);
    const percent = value == null ? 0 : Math.max(0, Math.min(100, (value / dimension.max) * 100));
    const status = scoreStatus(percent);
    return {
      ...dimension,
      value,
      percent,
      statusLabel: status.label,
      tone: status.tone,
    };
  }).filter((dimension) => dimension.value != null)
);

const feedbackDimensionRows = computed(() => {
  const structured = normalizeList(currentReport.value?.interview_dimensions, 6)
    .map((item, index) => {
      if (typeof item === "string") return null;
      const score = safeNumber(item?.score);
      const percent = score == null ? null : Math.max(0, Math.min(100, score));
      const status = scoreStatus(percent ?? 0);
      return {
        key: item?.key || item?.label || `signal-${index}`,
        label: cleanupReportText(item?.label) || INTERVIEW_SIGNAL_LABELS[index] || "面试信号",
        value: percent == null ? null : Math.round(percent),
        max: 100,
        percent: percent ?? 0,
        statusLabel: cleanupReportText(item?.verdict) || status.label,
        tone: status.tone,
        evidence: cleanupReportText(item?.evidence),
        improvement: cleanupReportText(item?.improvement),
      };
    })
    .filter(Boolean);
  if (structured.length) return structured;

  const correctnessPct = currentReport.value?.correctness != null ? (currentReport.value.correctness / 60) * 100 : null;
  const completenessPct = currentReport.value?.completeness != null ? (currentReport.value.completeness / 25) * 100 : null;
  const clarityPct = currentReport.value?.clarity != null ? (currentReport.value.clarity / 10) * 100 : null;
  const roleFitPct = currentReport.value?.role_fit != null ? (currentReport.value.role_fit / 5) * 100 : null;
  const logic = safeNumber(currentReport.value?.logic_score);
  const communication = safeNumber(currentReport.value?.communication_score);
  const knowledge = safeNumber(currentReport.value?.knowledge_score);
  const minRaw = rawFeedbackDimensionRows.value.length
    ? Math.min(...rawFeedbackDimensionRows.value.map((item) => item.percent))
    : null;
  const fallbackRows = [
    {
      label: "知识基础",
      percent: averageNumbers([correctnessPct, knowledge]),
      evidence: currentReport.value?.dimension_comments?.knowledge_score || "看关键概念和原理是否答准",
      improvement: "按定义、机制、例子补齐知识链路",
    },
    {
      label: "表达结构",
      percent: averageNumbers([clarityPct, logic, communication]),
      evidence: currentReport.value?.dimension_comments?.clarity || "看回答是否结论先行、层次清楚",
      improvement: "先给结论，再分点解释原因和例子",
    },
    {
      label: "方向命中",
      percent: averageNumbers([roleFitPct, completenessPct]),
      evidence: "看回答是否贴合题目核心和岗位关注点",
      improvement: "先判断题目考点，再展开相关机制",
    },
    {
      label: "工程取舍",
      percent: averageNumbers([roleFitPct, knowledge, completenessPct]),
      evidence: "看是否能讲场景、边界和技术选择",
      improvement: "补充适用场景、限制和替代方案",
    },
    {
      label: "亮点创新",
      percent: safeNumber(currentReport.value?.innovation_score) ?? averageNumbers([knowledge, logic, roleFitPct]),
      evidence: "看是否有扩展思考或独立判断",
      improvement: "加一个性能、稳定性或架构取舍视角",
    },
    {
      label: "风险控制",
      percent: minRaw,
      evidence: "看回答里最可能被追问击穿的薄弱处",
      improvement: "主动说明不确定点和验证方式",
    },
  ];
  return fallbackRows
    .filter((item) => item.percent != null)
    .map((item, index) => {
      const percent = Math.max(0, Math.min(100, item.percent));
      const status = scoreStatus(percent);
      return {
        key: `fallback-${index}`,
        label: item.label,
        value: Math.round(percent),
        max: 100,
        percent,
        statusLabel: status.label,
        tone: status.tone,
        evidence: cleanupReportText(item.evidence),
        improvement: cleanupReportText(item.improvement),
      };
    });
});

const strongestFeedbackDimension = computed(() =>
  [...feedbackDimensionRows.value].sort((a, b) => b.percent - a.percent)[0] || null
);
const weakestFeedbackDimension = computed(() =>
  [...feedbackDimensionRows.value].sort((a, b) => a.percent - b.percent)[0] || null
);

const feedbackPriorityLabel = computed(() => {
  if (!weakestFeedbackDimension.value) return "待生成";
  return weakestFeedbackDimension.value.percent >= 70 ? `相对短板：${weakestFeedbackDimension.value.label}` : `优先：${weakestFeedbackDimension.value.label}`;
});

const feedbackDiagnosisItems = computed(() => {
  const direct = normalizeList(currentReport.value?.diagnosis, 4)
    .map((item) => {
      if (typeof item === "string") {
        return { issue: item, evidence: "", impact: "", action: "" };
      }
      return {
        issue: cleanupReportText(item?.issue),
        evidence: cleanupReportText(item?.evidence),
        impact: cleanupReportText(item?.impact),
        action: cleanupReportText(item?.action),
      };
    })
    .filter((item) => item.issue);
  if (direct.length) return direct;

  const finalFocus = normalizeList(finalReport.value?.priority_focus, 4)
    .map((item) => {
      if (typeof item === "string") return { issue: item, evidence: "", impact: "", action: "" };
      return {
        issue: cleanupReportText(item?.issue),
        evidence: cleanupReportText(item?.why),
        impact: "",
        action: cleanupReportText(item?.action),
      };
    })
    .filter((item) => item.issue);
  if (finalFocus.length) return finalFocus;

  return [
    ...reportTextItems(currentReport.value?.weakness, 3),
    ...reportTextItems(finalReport.value?.weaknesses, 3),
  ].map((item, index) => ({
    issue: item,
    evidence: index === 0 && weakestFeedbackDimension.value ? `${weakestFeedbackDimension.value.label} 是当前相对低分项` : "",
    impact: "",
    action: "",
  })).slice(0, 4);
});

const feedbackStrengthItems = computed(() => {
  const structured = normalizeList(finalReport.value?.strength_items, 3);
  if (structured.length) return structured;
  const single = cleanupReportText(currentReport.value?.strength);
  return [...(single ? [single] : []), ...reportTextItems(finalReport.value?.strengths, 3)].slice(0, 3);
});

const feedbackActionItems = computed(() => {
  const items = [
    ...normalizeList(currentReport.value?.action_items, 4),
    ...normalizeList(finalReport.value?.action_items, 5),
    ...normalizeList(finalReport.value?.path_steps, 5),
    ...reportTextItems(currentReport.value?.suggestion, 3),
    ...reportTextItems(finalReport.value?.path, 5),
  ];
  const unique = [...new Set(items)].filter(Boolean);
  if (unique.length) return unique.slice(0, 5);
  if (weakestFeedbackDimension.value) {
    return [
      `优先补强“${weakestFeedbackDimension.value.label}”，下一轮回答时先列结论，再补原因和例子。`,
      "每个技术点按“定义、原理、场景、取舍”四步准备一版口述答案。",
      "下一轮面试结束后对比分数最低维度，确认是否有提升。",
    ];
  }
  return ["先完成一轮模拟面试，系统会根据评分生成针对性的训练清单。"];
});

const feedbackInterviewerView = computed(() => {
  const view = currentReport.value?.interviewer_view || {};
  const summary = finalReport.value?.interview_summary || {};
  const firstDiagnosis = feedbackDiagnosisItems.value[0];
  return {
    pass_signal:
      cleanupReportText(view.pass_signal) ||
      feedbackStrengthItems.value[0] ||
      cleanupReportText(summary.knowledge) ||
      "先完成一轮面试后生成加分信号。",
    risk_signal:
      cleanupReportText(view.risk_signal) ||
      firstDiagnosis?.issue ||
      cleanupReportText(summary.risk) ||
      "暂未形成明确扣分风险。",
    next_round_focus:
      cleanupReportText(view.next_round_focus) ||
      feedbackActionItems.value[0] ||
      cleanupReportText(summary.direction) ||
      "下一轮重点观察答题方向和表达结构。",
  };
});

const feedbackSignalCards = computed(() => [
  { label: "加分信号", value: feedbackInterviewerView.value.pass_signal, tone: "good" },
  { label: "扣分风险", value: feedbackInterviewerView.value.risk_signal, tone: "risk" },
  { label: "下轮重点", value: feedbackInterviewerView.value.next_round_focus, tone: "watch" },
]);

const feedbackAnswerRewrite = computed(() => cleanupReportText(currentReport.value?.answer_rewrite));

const feedbackQuickStats = computed(() => [
  { label: "综合分", value: feedbackScoreText.value },
  { label: "强信号", value: strongestFeedbackDimension.value?.label || "待生成" },
  { label: "风险点", value: weakestFeedbackDimension.value?.label || "待生成" },
]);

function normalizeTaskMessages(task = {}) {
  if (Array.isArray(task.chat_messages) && task.chat_messages.length) {
    return task.chat_messages
      .map((message) => ({
        role: message?.role === "assistant" ? "assistant" : "user",
        content: cleanupReportText(message?.content),
      }))
      .filter((message) => message.content);
  }
  return (Array.isArray(task.chat) ? task.chat : [])
    .map((content, index) => ({
      role: index % 2 === 0 ? "user" : "assistant",
      content: cleanupReportText(content),
    }))
    .filter((message) => message.content);
}

const detailedReportTasks = computed(() => {
  const source = selectedHistoryRecord.value?.tasks?.length ? selectedHistoryRecord.value.tasks : lastFeedbackTasks.value;
  return (Array.isArray(source) ? source : []).map((task, index) => {
    const score = task?.score || {};
    const scoreTotal = safeNumber(score.score_total);
    const status = scoreStatus(scoreTotal ?? 0);
    return {
      id: `${task?.keyword || "task"}-${index}`,
      index: index + 1,
      question: cleanupReportText(task?.question),
      keyword: cleanupReportText(task?.keyword || task?.question_metadata?.topic),
      roleLabel: cleanupReportText(task?.role_label),
      score,
      scoreText: scoreTotal == null ? "--" : Math.round(scoreTotal),
      tone: scoreTotal == null ? "watch" : status.tone,
      summary: cleanupReportText(score.summary),
      strength: cleanupReportText(score.strength),
      weakness: cleanupReportText(score.weakness),
      suggestion: cleanupReportText(score.suggestion),
      answerRewrite: cleanupReportText(score.answer_rewrite),
      diagnosis: normalizeList(score.diagnosis, 4).map((item) => {
        if (typeof item === "string") return { issue: item, evidence: "", impact: "", action: "" };
        return {
          issue: cleanupReportText(item?.issue),
          evidence: cleanupReportText(item?.evidence),
          impact: cleanupReportText(item?.impact),
          action: cleanupReportText(item?.action),
        };
      }),
      actionItems: normalizeList(score.action_items, 4),
      dimensions: normalizeList(score.interview_dimensions, 6)
        .map((item, dimensionIndex) => {
          if (typeof item === "string") return null;
          const dimensionScore = safeNumber(item?.score);
          const dimensionStatus = scoreStatus(dimensionScore ?? 0);
          return {
            key: `${item?.label || "dimension"}-${dimensionIndex}`,
            label: cleanupReportText(item?.label) || INTERVIEW_SIGNAL_LABELS[dimensionIndex] || "面试信号",
            score: dimensionScore == null ? "--" : Math.round(dimensionScore),
            percent: dimensionScore == null ? 0 : Math.max(0, Math.min(100, dimensionScore)),
            tone: dimensionStatus.tone,
            verdict: cleanupReportText(item?.verdict) || dimensionStatus.label,
            evidence: cleanupReportText(item?.evidence),
            improvement: cleanupReportText(item?.improvement),
          };
        })
        .filter(Boolean),
      messages: normalizeTaskMessages(task),
    };
  });
});

const detailedReportDimensionRows = computed(() => {
  const buckets = new Map();
  for (const task of detailedReportTasks.value) {
    for (const dimension of task.dimensions) {
      if (safeNumber(dimension.percent) == null) continue;
      const item = buckets.get(dimension.label) || { label: dimension.label, scores: [], evidence: "", improvement: "" };
      item.scores.push(dimension.percent);
      if (!item.evidence && dimension.evidence) item.evidence = dimension.evidence;
      if (!item.improvement && dimension.improvement) item.improvement = dimension.improvement;
      buckets.set(dimension.label, item);
    }
  }
  const rows = Array.from(buckets.values()).map((item) => {
    const percent = Math.round(item.scores.reduce((sum, score) => sum + score, 0) / item.scores.length);
    const status = scoreStatus(percent);
    return {
      label: item.label,
      percent,
      tone: status.tone,
      statusLabel: status.label,
      evidence: item.evidence,
      improvement: item.improvement,
    };
  });
  return rows.length ? rows : feedbackDimensionRows.value.map((item) => ({ ...item, percent: Math.round(item.percent) }));
});

const detailedReportMeta = computed(() => ({
  roleLabel: selectedHistoryRecord.value?.role_label || activeRoleLabel.value || "模拟面试",
  time: formatHistoryDate(selectedHistoryRecord.value?.ended_at || selectedHistoryRecord.value?.updated_at || new Date().toISOString()),
  taskCount: detailedReportTasks.value.length || selectedHistoryRecord.value?.tasks_completed || interviewProgress.value.completed_questions || 0,
  scoreText: feedbackScoreText.value,
  headline: feedbackSummaryLine.value,
}));

function openDetailedReport() {
  showDetailedReport.value = true;
}

function closeDetailedReport() {
  showDetailedReport.value = false;
}

async function exportDetailedReportPdf() {
  showDetailedReport.value = true;
  await nextTick();
  if (typeof window === "undefined") return;
  document.body.classList.add("print-detailed-report");
  const cleanup = () => document.body.classList.remove("print-detailed-report");
  window.addEventListener("afterprint", cleanup, { once: true });
  window.print();
  window.setTimeout(cleanup, 1600);
}
const showMessageSlider = computed(() => messageScrollMax.value > 0);
const messageThumbHeight = computed(() => {
  const trackHeight = Math.max(1, messageListClientHeight.value - 34);
  const sh = messageListScrollHeight.value;
  if (!messageListClientHeight.value || !sh) return 56;
  const ratio = trackHeight / Math.max(sh, 1);
  return Math.max(52, Math.round(trackHeight * ratio));
});
const messageThumbOffset = computed(() => {
  if (!messageScrollMax.value) return 0;
  const trackHeight = Math.max(1, messageListClientHeight.value - 34);
  const trackTravel = Math.max(0, trackHeight - messageThumbHeight.value);
  return (messageScrollValue.value / messageScrollMax.value) * trackTravel;
});

const showWeaknessSlider = computed(() => weaknessScrollMax.value > 0);
const weaknessThumbHeight = computed(() => {
  const track = Math.max(1, weaknessScrollClientHeight.value - 34);
  const sh = weaknessScrollScrollHeight.value;
  if (!weaknessScrollClientHeight.value || !sh) return 28;
  const ratio = track / Math.max(sh, 1);
  return Math.max(20, Math.round(track * ratio));
});
const weaknessThumbOffset = computed(() => {
  if (!weaknessScrollMax.value) return 0;
  const track = Math.max(1, weaknessScrollClientHeight.value - 34);
  const travel = Math.max(0, track - weaknessThumbHeight.value);
  return (weaknessScrollValue.value / weaknessScrollMax.value) * travel;
});

const showSidebarFocusSlider = computed(() => sidebarFocusScrollMax.value > 0);
const sidebarFocusThumbHeight = computed(() => {
  const track = Math.max(1, sidebarFocusScrollClientHeight.value - 34);
  const sh = sidebarFocusScrollScrollHeight.value;
  if (!sidebarFocusScrollClientHeight.value || !sh) return 28;
  const ratio = track / Math.max(sh, 1);
  return Math.max(20, Math.round(track * ratio));
});
const sidebarFocusThumbOffset = computed(() => {
  if (!sidebarFocusScrollMax.value) return 0;
  const track = Math.max(1, sidebarFocusScrollClientHeight.value - 34);
  const travel = Math.max(0, track - sidebarFocusThumbHeight.value);
  return (sidebarFocusScrollValue.value / sidebarFocusScrollMax.value) * travel;
});

const actionPlan = computed(() => [
  hasActiveSession.value ? "先回到当前进行中的面试，把这一场完整结束。" : "开始一轮新的模拟面试，先建立最近一次学习记录。",
  currentReport.value?.weakness
    ? `围绕“${currentReport.value.weakness}”补 1 个定义和 1 个真实场景。`
    : "针对最近方向补 1 个核心概念定义和 1 个实际例子。",
  "下一轮优先练“概念解释 + 原理说明 + 应用场景”三段式表达。",
]);

async function scrollMessagesToBottom(behavior = "smooth") {
  await nextTick();
  const el = messageListRef.value;
  if (!el) return;
  el.scrollTo({
    top: el.scrollHeight,
    behavior,
  });
  updateMessageScrollMetrics();
}

function updateMessageScrollMetrics() {
  const el = messageListRef.value;
  if (!el) return;
  messageScrollMax.value = Math.max(0, el.scrollHeight - el.clientHeight);
  messageScrollValue.value = Math.min(messageScrollMax.value, el.scrollTop);
  messageListClientHeight.value = el.clientHeight;
  messageListScrollHeight.value = el.scrollHeight;
}

function updateWeaknessScrollMetrics() {
  const el = weaknessScrollEl.value;
  if (!el) return;
  weaknessScrollMax.value = Math.max(0, el.scrollHeight - el.clientHeight);
  weaknessScrollValue.value = Math.min(weaknessScrollMax.value, el.scrollTop);
  weaknessScrollClientHeight.value = el.clientHeight;
  weaknessScrollScrollHeight.value = el.scrollHeight;
}

function updateSidebarFocusScrollMetrics() {
  const el = sidebarFocusScrollEl.value;
  if (!el) return;
  sidebarFocusScrollMax.value = Math.max(0, el.scrollHeight - el.clientHeight);
  sidebarFocusScrollValue.value = Math.min(sidebarFocusScrollMax.value, el.scrollTop);
  sidebarFocusScrollClientHeight.value = el.clientHeight;
  sidebarFocusScrollScrollHeight.value = el.scrollHeight;
}

function handleWeaknessThumbMouseDown(event) {
  if (!showWeaknessSlider.value) return;
  isDraggingWeakness.value = true;
  weaknessDragStartY.value = event.clientY;
  weaknessDragStartScroll.value = weaknessScrollValue.value;
  event.preventDefault();
}

function handleSidebarFocusThumbMouseDown(event) {
  if (!showSidebarFocusSlider.value) return;
  isDraggingSidebarFocus.value = true;
  sidebarFocusDragStartY.value = event.clientY;
  sidebarFocusDragStartScroll.value = sidebarFocusScrollValue.value;
  event.preventDefault();
}

function handleWeaknessTrackClick(event) {
  const el = weaknessScrollEl.value;
  const track = weaknessScrollbarRef.value;
  if (!el || !track || !weaknessScrollMax.value) return;
  const rect = track.getBoundingClientRect();
  const clickY = event.clientY - rect.top;
  const thumbCenter = weaknessThumbHeight.value / 2;
  const usable = Math.max(1, rect.height - weaknessThumbHeight.value);
  const ratio = Math.min(Math.max((clickY - thumbCenter) / usable, 0), 1);
  el.scrollTop = ratio * weaknessScrollMax.value;
  updateWeaknessScrollMetrics();
}

function handleSidebarFocusTrackClick(event) {
  const el = sidebarFocusScrollEl.value;
  const track = sidebarFocusScrollbarRef.value;
  if (!el || !track || !sidebarFocusScrollMax.value) return;
  const rect = track.getBoundingClientRect();
  const clickY = event.clientY - rect.top;
  const thumbCenter = sidebarFocusThumbHeight.value / 2;
  const usable = Math.max(1, rect.height - sidebarFocusThumbHeight.value);
  const ratio = Math.min(Math.max((clickY - thumbCenter) / usable, 0), 1);
  el.scrollTop = ratio * sidebarFocusScrollMax.value;
  updateSidebarFocusScrollMetrics();
}

function loadSpeechVoices() {
  if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
  speechVoices.value = window.speechSynthesis.getVoices() || [];
}

function syncTargetRoleToBackendRole() {
  const backendRole = selectedTargetRoleMeta.value?.backendRole;
  if (backendRole && availableRoles.value.some((role) => role.id === backendRole)) {
    selectedRole.value = backendRole;
  } else if (availableRoles.value.length && !availableRoles.value.some((role) => role.id === selectedRole.value)) {
    selectedRole.value = availableRoles.value[0].id;
  }
  const roleMeta = availableRoles.value.find((item) => item.id === selectedRole.value);
  activeRoleLabel.value = selectedTargetRoleMeta.value?.label || roleMeta?.label || activeRoleLabel.value;
}

function learningPlanStorageKey() {
  const identity = currentUser.value?.uid || currentUser.value?.username || "guest";
  return `ai-interview-learning-plan:${identity}`;
}

function saveLearningPlanState() {
  if (!currentUser.value || typeof window === "undefined") return;
  window.localStorage.setItem(
    learningPlanStorageKey(),
    JSON.stringify({
      ready: learningPlanReady.value,
      selectedTargetRole: selectedTargetRole.value,
      selectedFocusTopics: selectedFocusTopics.value,
      jobTrainingPlan: jobTrainingPlan.value,
      jobDescriptionText: jobDescriptionText.value,
    })
  );
}

function loadLearningPlanState() {
  if (!currentUser.value || typeof window === "undefined") return;
  try {
    const raw = window.localStorage.getItem(learningPlanStorageKey());
    if (!raw) {
      learningPlanReady.value = false;
      maybePromptLearningPlanDialog();
      return;
    }
    const saved = JSON.parse(raw);
    if (saved?.selectedTargetRole && CORE_TARGET_ROLES.some((role) => role.id === saved.selectedTargetRole)) {
      selectedTargetRole.value = saved.selectedTargetRole;
    }
    selectedFocusTopics.value = Array.isArray(saved?.selectedFocusTopics) ? saved.selectedFocusTopics : [];
    jobTrainingPlan.value = saved?.jobTrainingPlan || null;
    jobDescriptionText.value = saved?.jobDescriptionText || "";
    learningPlanReady.value = Boolean(saved?.ready);
    syncTargetRoleToBackendRole();
    maybePromptLearningPlanDialog();
  } catch {
    learningPlanReady.value = false;
    maybePromptLearningPlanDialog();
  }
}

function maybePromptLearningPlanDialog() {
  if (!currentUser.value || learningPlanReady.value || currentPage.value !== "home") return;
  learningPlanDialogMode.value = "preset";
  showLearningPlanDialog.value = true;
}

function openLearningPlanDialog(mode = "preset") {
  learningPlanDialogMode.value = mode;
  showLearningPlanDialog.value = true;
}

function closeLearningPlanDialog() {
  showLearningPlanDialog.value = false;
}

function selectTargetRole(roleId) {
  learningPlanDialogMode.value = "preset";
  selectedTargetRole.value = roleId;
  selectedFocusTopics.value = [];
  customFocusTopic.value = "";
  jobPlanError.value = "";
  jobTrainingPlan.value = null;
  syncTargetRoleToBackendRole();
  saveLearningPlanState();
}

function selectCustomTargetRole() {
  learningPlanDialogMode.value = "custom";
  jobPlanError.value = "";
}

function addFocusTopic(topic) {
  const cleanTopic = String(topic || "").trim();
  if (!cleanTopic) return;
  if (!selectedFocusTopics.value.some((item) => item.toLowerCase() === cleanTopic.toLowerCase())) {
    selectedFocusTopics.value = [...selectedFocusTopics.value, cleanTopic];
  }
  saveLearningPlanState();
}

function addCustomFocusTopic() {
  const topic = customFocusTopic.value.trim();
  if (!topic) return;
  addFocusTopic(topic);
  customFocusTopic.value = "";
}

function removeCustomFocusTopic(topic) {
  selectedFocusTopics.value = selectedFocusTopics.value.filter((item) => item !== topic);
  saveLearningPlanState();
}

function completeLearningPlanSetup() {
  learningPlanReady.value = true;
  syncTargetRoleToBackendRole();
  saveLearningPlanState();
  showLearningPlanDialog.value = false;
  statusText.value = `已设置求职目标：${selectedTargetRoleMeta.value?.label || activeRoleLabel.value}`;
}

function editLearningPlanSetup() {
  openLearningPlanDialog(jobTrainingPlan.value ? "custom" : "preset");
}

async function generateJobTrainingPlan(options = {}) {
  const jd = jobDescriptionText.value.trim();
  if (!jd) {
    jobPlanError.value = "请先粘贴招聘需求。";
    return;
  }

  jobPlanBusy.value = true;
  jobPlanError.value = "";
  try {
    const data = await api("/api/job/training-plan/", {
      method: "POST",
      body: JSON.stringify({
        job_description: jd,
        target_roles: CORE_TARGET_ROLES,
        current_role: selectedRole.value,
      }),
    });
    const plan = data.plan || {};
    jobTrainingPlan.value = plan;
    if (plan.preferred_target_role_id) {
      selectedTargetRole.value = plan.preferred_target_role_id;
      syncTargetRoleToBackendRole();
    }
    if (plan.backend_role_id && availableRoles.value.some((role) => role.id === plan.backend_role_id)) {
      selectedRole.value = plan.backend_role_id;
    }
    const recommended = new Set(roleRecommendedDirections.value.map((item) => item.toLowerCase()));
    selectedFocusTopics.value = (plan.focus_topics || [])
      .map((item) => String(item || "").trim())
      .filter(Boolean)
      .filter((item) => !recommended.has(item.toLowerCase()));
    activeRoleLabel.value = plan.target_role_label || selectedTargetRoleMeta.value?.label || activeRoleLabel.value;
    if (options.markReady !== false) {
      learningPlanReady.value = true;
      showLearningPlanDialog.value = false;
    }
    saveLearningPlanState();
    statusText.value = options.markReady === false ? "已生成岗位训练方案，请确认学习内容。" : "已根据招聘需求生成岗位训练方案。";
  } catch (error) {
    jobPlanError.value = error.message;
    statusText.value = `训练方案生成失败：${error.message}`;
  } finally {
    jobPlanBusy.value = false;
  }
}

function getPreferredSpeechVoice() {
  if (!speechVoices.value.length) return null;
  const preferredMatchers = [/xiaoxiao/i, /xiaoyi/i, /zh-cn/i, /yunxi/i, /tingting/i, /mei/i];
  for (const matcher of preferredMatchers) {
    const voice = speechVoices.value.find((item) => matcher.test(`${item.name} ${item.lang}`));
    if (voice) return voice;
  }
  return speechVoices.value.find((item) => item.lang?.toLowerCase().startsWith("zh")) || speechVoices.value[0];
}

function stopAssistantSpeech() {
  if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
}

function stopAssistantPlayback(options = {}) {
  if (options.invalidate !== false) {
    speechPlaybackVersion.value += 1;
  }
  if (activeSpeechRequestController.value) {
    activeSpeechRequestController.value.abort();
    activeSpeechRequestController.value = null;
  }
  stopActiveAudio();
  stopAssistantSpeech();
}

function speakWithBrowserVoice(text) {
  if (typeof window === "undefined" || !("speechSynthesis" in window)) return Promise.resolve(false);
  const cleanText = String(text || "").trim();
  if (!cleanText) return Promise.resolve(false);

  return new Promise((resolve) => {
    stopAssistantSpeech();
    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.lang = "zh-CN";
    utterance.rate = 0.96;
    utterance.pitch = 1.02;
    const voice = getPreferredSpeechVoice();
    if (voice) utterance.voice = voice;
    utterance.onend = () => resolve(true);
    utterance.onerror = () => resolve(false);
    window.speechSynthesis.speak(utterance);
  });
}

async function speakAssistantMessage(content) {
  if (!ttsEnabled.value) return;

  const text = String(content || "")
    .replace(/\n+/g, "。")
    .replace(/\s+/g, " ")
    .trim();
  if (!text) return;

  const speechKey = text.slice(0, 280);
  const now = Date.now();
  if (lastSpokenMessage.value.key === speechKey && now - lastSpokenMessage.value.at < 8000) {
    return;
  }
  lastSpokenMessage.value = { key: speechKey, at: now };

  const playbackId = speechPlaybackVersion.value + 1;
  speechPlaybackVersion.value = playbackId;
  if (activeSpeechRequestController.value) {
    activeSpeechRequestController.value.abort();
    activeSpeechRequestController.value = null;
  }
  stopActiveAudio();
  stopAssistantSpeech();

  const controller = new AbortController();
  activeSpeechRequestController.value = controller;
  try {
    const data = await api("/api/tts/speak/", {
      method: "POST",
      signal: controller.signal,
      body: JSON.stringify({ text }),
    });
    if (activeSpeechRequestController.value === controller) {
      activeSpeechRequestController.value = null;
    }
    if (playbackId !== speechPlaybackVersion.value || !ttsEnabled.value) return;
    if (data.audio_url) {
      await playAssistantAudio(data.audio_url, playbackId);
      return;
    }
  } catch (error) {
    if (error?.name === "AbortError") return;
    console.error("TTS error:", error);
  } finally {
    if (activeSpeechRequestController.value === controller) {
      activeSpeechRequestController.value = null;
    }
  }

  return;
}

function stopActiveAudio() {
  if (activeAudioEl.value) {
    activeAudioEl.value.pause();
    activeAudioEl.value.currentTime = 0;
    activeAudioEl.value = null;
  }
}

async function playAssistantAudio(audioUrl, playbackId = speechPlaybackVersion.value) {
  if (playbackId !== speechPlaybackVersion.value || !ttsEnabled.value) return null;
  stopActiveAudio();
  const audio = new Audio(audioUrl);
  activeAudioEl.value = audio;
  await new Promise((resolve, reject) => {
    audio.onended = () => {
      if (activeAudioEl.value === audio) activeAudioEl.value = null;
      resolve();
    };
    audio.onerror = () => {
      if (activeAudioEl.value === audio) activeAudioEl.value = null;
      reject(new Error("音频播放失败"));
    };
    audio.play().catch((error) => {
      if (activeAudioEl.value === audio) activeAudioEl.value = null;
      reject(error);
    });
  });
  if (playbackId === speechPlaybackVersion.value && ttsEnabled.value && isImmersivePage.value) {
    scheduleImmersiveAutoRecording();
  }
  return audio;
}

function disableVideoModeForImmersive() {
  if (!videoEnabled.value) return;
  videoEnabled.value = false;
  stopVideoPolling();
  currentlyPlayingVideoUrl.value = "";
  popupVideoUrl.value = "";
  videoGenerationStatus.value = "idle";
}

function toggleVideo() {
  videoEnabled.value = !videoEnabled.value;
  if (videoEnabled.value) {
    videoPanelLeft.value = window.innerWidth - 400 - 20;
    videoPanelTop.value = 120;
    videoErrorMessage.value = "";
  } else {
    stopVideoPolling();
    currentlyPlayingVideoUrl.value = "";
    popupVideoUrl.value = "";
    videoGenerationStatus.value = "idle";
    stopAssistantPlayback();
  }
}

function enterImmersiveMode() {
  stopAssistantPlayback();
  currentPage.value = "immersive";
  enableTtsForImmersiveMode();
  disableVideoModeForImmersive();
  if (voicePracticeStarted.value && latestAssistantMessage.value) {
    speakAssistantMessage(latestAssistantMessage.value);
  }
}

function exitImmersiveMode() {
  currentPage.value = "home";
}

function enableTtsForImmersiveMode() {
  if (ttsSupported.value) {
    ttsEnabled.value = true;
  }
}

function interruptAssistant() {
  suppressNextImmersiveAutoListen.value = true;
  stopAssistantPlayback();
  stopVideoPolling();
  currentlyPlayingVideoUrl.value = "";
  popupVideoUrl.value = "";
  videoGenerationStatus.value = "idle";
  if (voicePracticeStarted.value) {
    statusText.value = "已打断面试官语音，可以继续口述回答。";
  }
}

function startVoiceAnalysisTimer() {
  lastVoiceAnswerDuration.value = 0;
  voiceRecordingStartedAt.value = Date.now();
  voiceAnalysisNow.value = Date.now();
  if (voiceAnalysisTimerRef.value) clearInterval(voiceAnalysisTimerRef.value);
  voiceAnalysisTimerRef.value = setInterval(() => {
    voiceAnalysisNow.value = Date.now();
  }, 500);
}

function stopVoiceAnalysisTimer() {
  if (voiceRecordingStartedAt.value) {
    lastVoiceAnswerDuration.value = Math.max(1, Math.round((Date.now() - voiceRecordingStartedAt.value) / 1000));
  }
  voiceRecordingStartedAt.value = 0;
  if (voiceAnalysisTimerRef.value) {
    clearInterval(voiceAnalysisTimerRef.value);
    voiceAnalysisTimerRef.value = null;
  }
}

function pushVoicePracticeMessage(content, role = "assistant", options = {}) {
  voicePracticeMessages.value.push({
    role,
    content,
    keyword: voiceCurrentKeyword.value || voicePracticeQuestion.value?.topic || "",
  });
  if (role === "assistant" && options.speak !== false) {
    speakAssistantMessage(content);
  }
}

async function startVoicePracticeSession() {
  if (busy.value || voiceBusy.value) return;
  stopAssistantPlayback();
  interviewPendingAction.value = "start";
  busy.value = true;
  voicePracticeEvaluation.value = null;
  voiceTranscriptDraft.value = "";
  lastVoiceAnswerDuration.value = 0;
  voiceCurrentReport.value = null;
  voiceFinalReport.value = null;
  voiceLastFeedbackTasks.value = [];
  voicePracticeMessages.value = [];
  voiceSessionId.value = "";
  voiceCurrentKeyword.value = "";
  voiceInterviewProgress.value = {
    current_question_number: 0,
    planned_questions: selectedQuestionCount.value,
    completed_questions: 0,
    current_turn: 0,
    max_turns: 2,
    remaining_questions: selectedQuestionCount.value,
  };

  try {
    const data = await api("/api/session/start/", {
      method: "POST",
      body: JSON.stringify({
        role: effectiveInterviewRoleId.value,
        question_count: selectedQuestionCount.value,
        focus_topics: roleTrainingDirections.value,
        target_role_label: selectedTargetRoleMeta.value?.label,
        resume_context: resumeContextText.value,
        session_mode: "voice",
      }),
    });
    voiceSessionId.value = data.session.session_id;
    voiceCurrentKeyword.value = data.keyword;
    applyVoiceProgressPayload(data.progress || data.session || {});
    voiceActiveRoleLabel.value = data.role_label || selectedTargetRoleMeta.value?.label || selectedRoleMeta.value?.label || "语音面试";
    voicePracticeRole.value = data.job_role || effectiveInterviewRoleId.value;
    voicePracticeRoleLabel.value = data.role_label || voiceActiveRoleLabel.value;
    voicePracticeQuestion.value = {
      question: data.question,
      topic: data.keyword,
      category_label: data.role_label || voiceActiveRoleLabel.value,
    };
    voicePracticeStarted.value = true;
    pushVoicePracticeMessage(data.question);
    statusText.value = `全语音模拟面试已开始：${voiceActiveRoleLabel.value} / ${data.keyword}`;
  } catch (error) {
    statusText.value = `语音面试启动失败：${error.message}`;
  } finally {
    busy.value = false;
    interviewPendingAction.value = "";
  }
}

async function endVoicePracticeSession() {
  if (voiceSessionId.value) {
    await finishVoicePracticeSession();
    return;
  }
  stopAssistantPlayback();
  cancelVoiceRecordingForManualSend();
  voicePracticeStarted.value = false;
  voiceSessionId.value = "";
  voiceCurrentKeyword.value = "";
  statusText.value = "语音面试已结束。";
}

async function submitVoicePracticeAnswer(text) {
  const cleanText = String(text || "").trim();
  if (!cleanText || !voiceSessionId.value) return;

  stopAssistantPlayback();
  voiceTranscriptSubmitting.value = true;
  busy.value = true;
  voiceBusy.value = true;
  voiceTranscriptDraft.value = "";
  pushVoicePracticeMessage(cleanText, "user", { speak: false });
  try {
    const data = await api(`/api/session/${voiceSessionId.value}/voice-message/`, {
      method: "POST",
      body: JSON.stringify({
        message: cleanText,
        delivery_metrics: buildVoiceDeliveryMetrics(),
      }),
    });
    await applyVoiceInterviewReply(data);
    if (data.status !== "completed") {
      statusText.value = "语音回答已提交，当前记录会写入模拟面试训练记录。";
    }
  } catch (error) {
    statusText.value = `语音回答提交失败：${error.message}`;
  } finally {
    busy.value = false;
    voiceBusy.value = false;
    voiceTranscriptSubmitting.value = false;
  }
}

async function handleImmersivePrimaryAction() {
  enableTtsForImmersiveMode();
  disableVideoModeForImmersive();
  if (!voicePracticeStarted.value) {
    await startVoicePracticeSession();
    return;
  }
  if (busy.value || voiceBusy.value) return;
  if (isRecording.value) {
    stopVoiceRecording();
  } else {
    startVoiceRecording();
  }
}

function scheduleImmersiveAutoRecording() {
  window.setTimeout(() => {
    if (suppressNextImmersiveAutoListen.value) {
      suppressNextImmersiveAutoListen.value = false;
      return;
    }
    if (
      !isImmersivePage.value ||
      !voicePracticeStarted.value ||
      !voiceSupported.value ||
      busy.value ||
      voiceBusy.value ||
      isRecording.value ||
      showTranscriptEditDialog.value
    ) {
      return;
    }
    startVoiceRecording();
  }, 350);
}

function handleImmersiveKeydown(event) {
  if (event.key === "Escape" && isImmersivePage.value) {
    exitImmersiveMode();
  }
}

async function generateInterviewerVideo(text) {
  if (!videoEnabled.value) return;
  isGeneratingVideo.value = true;
  videoGenerationStatus.value = "processing";
  videoErrorMessage.value = "";
  interviewerVideoUrl.value = "";   // Clear any stale video immediately
  pendingVideoId.value = "";

  try {
    const data = await api("/api/avatar/generate/", {
      method: "POST",
      body: JSON.stringify({ text }),
    });

    pendingVideoId.value = data.video_id || "";

    if (pendingVideoId.value) {
      startVideoPolling();
    }
  } catch (error) {
    videoGenerationStatus.value = "error";
    videoErrorMessage.value = `视频生成失败：${error.message}`;
    console.error("Video generation error:", error);
  } finally {
    isGeneratingVideo.value = false;
  }
}

function startVideoPolling() {
  if (videoPollingTimer.value) {
    clearInterval(videoPollingTimer.value);
  }
  videoPollingTimer.value = setInterval(async () => {
    if (!pendingVideoId.value) {
      stopVideoPolling();
      return;
    }
    try {
      const data = await api(`/api/avatar/status/${pendingVideoId.value}/`);
      if (data.status === "ready") {
        if (data.video_url) {
          currentlyPlayingVideoUrl.value = `/api/avatar/video/?path=${encodeURIComponent(data.video_url)}`;
        }
        videoGenerationStatus.value = "ready";
        stopVideoPolling();
      } else if (data.status === "error") {
        videoGenerationStatus.value = "error";
        videoErrorMessage.value = data.message || "视频生成失败";
        stopVideoPolling();
      }
    } catch {
      // Keep polling on network errors
    }
  }, 3000);
}

function stopVideoPolling() {
  if (videoPollingTimer.value) {
    clearInterval(videoPollingTimer.value);
    videoPollingTimer.value = null;
  }
}

function onPopupVideoEnded() {
  currentlyPlayingVideoUrl.value = "";
}

function onPanelDragStart(e) {
  videoPanelDragging.value = true;
  const clientX = e.touches ? e.touches[0].clientX : e.clientX;
  const clientY = e.touches ? e.touches[0].clientY : e.clientY;
  videoPanelDragOffset.value = {
    x: clientX - videoPanelLeft.value,
    y: clientY - videoPanelTop.value,
  };
  document.addEventListener("mousemove", onPanelDragMove);
  document.addEventListener("mouseup", onPanelDragEnd);
  document.addEventListener("touchmove", onPanelDragMove, { passive: false });
  document.addEventListener("touchend", onPanelDragEnd);
}

function onPanelDragMove(e) {
  if (!videoPanelDragging.value) return;
  e.preventDefault();
  const clientX = e.touches ? e.touches[0].clientX : e.clientX;
  const clientY = e.touches ? e.touches[0].clientY : e.clientY;
  videoPanelLeft.value = Math.max(0, clientX - videoPanelDragOffset.value.x);
  videoPanelTop.value = Math.max(0, Math.min(window.innerHeight - 400, clientY - videoPanelDragOffset.value.y));
}

function onPanelDragEnd() {
  videoPanelDragging.value = false;
  document.removeEventListener("mousemove", onPanelDragMove);
  document.removeEventListener("mouseup", onPanelDragEnd);
  document.removeEventListener("touchmove", onPanelDragMove);
  document.removeEventListener("touchend", onPanelDragEnd);
}

function pickRecorderMimeType() {
  if (typeof MediaRecorder === "undefined" || typeof MediaRecorder.isTypeSupported !== "function") {
    return "";
  }
  const mimeTypes = [
    "audio/webm;codecs=opus",
    "audio/webm",
    "audio/ogg;codecs=opus",
    "audio/mp4",
  ];
  return mimeTypes.find((item) => MediaRecorder.isTypeSupported(item)) || "";
}

function audioExtensionFromMimeType(mimeType) {
  if (mimeType.includes("ogg")) return "ogg";
  if (mimeType.includes("mp4")) return "m4a";
  if (mimeType.includes("mpeg")) return "mp3";
  if (mimeType.includes("wav")) return "wav";
  return "webm";
}

function handleScrollbarTrackClick(event) {
  const el = messageListRef.value;
  const track = messageScrollbarRef.value;
  if (!el || !track || !messageScrollMax.value) return;
  const rect = track.getBoundingClientRect();
  const clickY = event.clientY - rect.top;
  const thumbCenter = messageThumbHeight.value / 2;
  const usable = Math.max(1, rect.height - messageThumbHeight.value);
  const ratio = Math.min(Math.max((clickY - thumbCenter) / usable, 0), 1);
  const nextScroll = ratio * messageScrollMax.value;
  el.scrollTop = nextScroll;
  updateMessageScrollMetrics();
}

function handleScrollbarThumbMouseDown(event) {
  if (!showMessageSlider.value) return;
  isDraggingScrollbar.value = true;
  dragStartY.value = event.clientY;
  dragStartScroll.value = messageScrollValue.value;
  event.preventDefault();
}

function handleWindowMouseMove(event) {
  if (avatarDrag.active) {
    handleAvatarDrag(event);
  }
  if (isDraggingScrollbar.value) {
    const el = messageListRef.value;
    const track = messageScrollbarRef.value;
    if (!el || !track || !messageScrollMax.value) return;
    const usable = Math.max(1, track.clientHeight - messageThumbHeight.value);
    const deltaY = event.clientY - dragStartY.value;
    const nextRatio = (dragStartScroll.value + (deltaY / usable) * messageScrollMax.value) / messageScrollMax.value;
    const nextScroll = Math.min(Math.max(nextRatio, 0), 1) * messageScrollMax.value;
    el.scrollTop = nextScroll;
    updateMessageScrollMetrics();
  }
  if (isDraggingWeakness.value) {
    const el = weaknessScrollEl.value;
    const track = weaknessScrollbarRef.value;
    if (!el || !track || !weaknessScrollMax.value) return;
    const usable = Math.max(1, track.clientHeight - weaknessThumbHeight.value);
    const deltaY = event.clientY - weaknessDragStartY.value;
    const nextRatio = (weaknessDragStartScroll.value + (deltaY / usable) * weaknessScrollMax.value) / weaknessScrollMax.value;
    el.scrollTop = Math.min(Math.max(nextRatio, 0), 1) * weaknessScrollMax.value;
    updateWeaknessScrollMetrics();
  }
  if (isDraggingSidebarFocus.value) {
    const el = sidebarFocusScrollEl.value;
    const track = sidebarFocusScrollbarRef.value;
    if (!el || !track || !sidebarFocusScrollMax.value) return;
    const usable = Math.max(1, track.clientHeight - sidebarFocusThumbHeight.value);
    const deltaY = event.clientY - sidebarFocusDragStartY.value;
    const nextRatio = (sidebarFocusDragStartScroll.value + (deltaY / usable) * sidebarFocusScrollMax.value) / sidebarFocusScrollMax.value;
    el.scrollTop = Math.min(Math.max(nextRatio, 0), 1) * sidebarFocusScrollMax.value;
    updateSidebarFocusScrollMetrics();
  }
}

function handleWindowMouseUp() {
  isDraggingScrollbar.value = false;
  isDraggingWeakness.value = false;
  isDraggingSidebarFocus.value = false;
  stopAvatarDrag();
}

async function api(path, options = {}) {
  const isFormData = typeof FormData !== "undefined" && options.body instanceof FormData;
  const headers = {
    ...(isFormData ? {} : { "Content-Type": "application/json" }),
    ...(options.headers || {}),
  };
  const response = await fetch(path, {
    headers,
    credentials: "include",
    ...options,
  });
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json") ? await response.json() : {};
  if (!response.ok) {
    throw new Error(data.error || "请求失败");
  }
  return data;
}

function applyAuthContext(data, options = {}) {
  currentUser.value = data?.user || null;
  userSummary.value = data?.summary || {
    completed_sessions: 0,
    average_score: null,
    recent_learning_minutes: 0,
    question_practice_count: 0,
    recent_sessions: [],
    study_activities: [],
    active_session: null,
    active_voice_session: null,
    latest_focus: "",
    latest_role_label: "",
    latest_activity_at: "",
  };
  studyActivities.value = userSummary.value?.study_activities || [];
  profileForm.value = {
    display_name: currentUser.value?.display_name || "",
    bio: currentUser.value?.bio || "",
    avatar: null,
    remove_avatar: false,
  };
  loadLearningPlanState();
  loadResumeProfile();

  if (options.restoreSession !== false) {
    if (userSummary.value?.active_session?.session?.session_id) {
      restoreActiveSession(userSummary.value.active_session);
    }
    if (userSummary.value?.active_voice_session?.session?.session_id) {
      restoreActiveVoiceSession(userSummary.value.active_voice_session);
    }
  }
}

function applyResumePayload(payload = {}) {
  resumeData.value = normalizeResumeData(payload.data || {});
  selectedResumeTemplate.value = payload.template || "classic";
  resumeRawText.value = payload.raw_text || "";
  resumeUploadedFileName.value = payload.uploaded_file_name || "";
  resumeEditMode.value = !hasResumeData(resumeData.value, resumeRawText.value);
}

function applyStudyActivityPayload(payload = {}) {
  if (Array.isArray(payload.activities)) {
    studyActivities.value = payload.activities;
  }
  if (payload.summary) {
    userSummary.value = payload.summary;
  }
}

function activityTypeLabel(type) {
  if (type === "blog") return "普通分享";
  return STUDY_ACTIVITY_TYPES.find((item) => item.id === type)?.label || "博客";
}

function formatActivityTime(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString("zh-CN", {
    month: "numeric",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

async function loadStudyActivities() {
  if (!currentUser.value) return;
  studyActivityError.value = "";
  try {
    const data = await api("/api/study/activities/");
    applyStudyActivityPayload(data);
  } catch (error) {
    studyActivityError.value = `学习动态加载失败：${error.message}`;
  }
}

async function publishStudyActivity() {
  const payload = {
    activity_type: studyActivityForm.value.activity_type,
    title: studyActivityForm.value.title.trim(),
    content: studyActivityForm.value.content.trim(),
    link_url: studyActivityForm.value.link_url.trim(),
  };
  if (!payload.title && !payload.content && !payload.link_url) {
    studyActivityError.value = "先写一点博客内容，或者贴一个外链。";
    return;
  }
  studyActivityBusy.value = true;
  studyActivityError.value = "";
  try {
    const data = await api("/api/study/activities/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    applyStudyActivityPayload(data);
    studyActivityForm.value = { activity_type: "checkin", title: "", content: "", link_url: "" };
  } catch (error) {
    studyActivityError.value = error.message;
  } finally {
    studyActivityBusy.value = false;
  }
}

async function removeStudyActivity(activityId) {
  if (!activityId) return;
  studyActivityError.value = "";
  try {
    const data = await api(`/api/study/activities/${activityId}/`, {
      method: "DELETE",
    });
    applyStudyActivityPayload(data);
  } catch (error) {
    studyActivityError.value = error.message;
  }
}

async function loadResumeProfile() {
  if (!currentUser.value) return;
  resumeError.value = "";
  try {
    const data = await api("/api/resume/");
    applyResumePayload(data.resume || {});
  } catch (error) {
    resumeError.value = `简历加载失败：${error.message}`;
  }
}

async function saveResumeProfile() {
  resumeBusy.value = true;
  resumeError.value = "";
  resumeSaved.value = "";
  try {
    const data = await api("/api/resume/", {
      method: "POST",
      body: JSON.stringify({
        data: resumeData.value,
        template: selectedResumeTemplate.value,
        raw_text: resumeRawText.value,
      }),
    });
    applyResumePayload(data.resume || {});
    resumeEditMode.value = false;
    resumeSaved.value = "简历已保存，后续模拟面试会结合这些内容提问。";
  } catch (error) {
    resumeError.value = error.message;
  } finally {
    resumeBusy.value = false;
  }
}

function addResumeItem(section) {
  const itemMap = {
    education: { school: "", degree: "", major: "", period: "", highlights: "" },
    projects: { name: "", role: "", period: "", tech: "", description: "", highlights: "" },
    experience: { company: "", title: "", period: "", description: "", highlights: "" },
  };
  resumeData.value[section] = [...(resumeData.value[section] || []), { ...itemMap[section] }];
}

function removeResumeItem(section, index) {
  const current = resumeData.value[section] || [];
  if (current.length <= 1) return;
  resumeData.value[section] = current.filter((_, itemIndex) => itemIndex !== index);
}

function openResumeFilePicker() {
  resumeFileInputRef.value?.click();
}

async function onResumeFileChange(event) {
  const file = event.target.files?.[0];
  if (!file) return;
  const formData = new FormData();
  formData.append("resume", file);
  resumeUploadBusy.value = true;
  resumeError.value = "";
  resumeSaved.value = "";
  try {
    const data = await api("/api/resume/upload/", {
      method: "POST",
      body: formData,
    });
    applyResumePayload(data.resume || {});
    resumeEditMode.value = false;
    resumeSaved.value = "简历文件已上传，面试官会结合上传内容追问。";
  } catch (error) {
    resumeError.value = error.message;
  } finally {
    resumeUploadBusy.value = false;
    if (resumeFileInputRef.value) resumeFileInputRef.value.value = "";
  }
}

function restoreActiveSession(activeSession) {
  const restoredSessionId = activeSession?.session?.session_id;
  if (!restoredSessionId) return;
  if (activeSession?.session?.session_mode === "voice") {
    restoreActiveVoiceSession(activeSession);
    return;
  }

  sessionId.value = restoredSessionId;
  currentKeyword.value = activeSession.keyword || activeSession.session.current_keyword || "";
  activeRoleLabel.value = activeSession.role_label || activeSession.session.role_label || activeRoleLabel.value;
  messages.value = (activeSession.messages || []).map((message) => ({
    ...message,
    keyword: activeSession.keyword || message.keyword,
  }));
  currentReport.value = activeSession.last_report || null;
  finalReport.value = activeSession.final_report || null;
  interviewStarted.value = activeSession.status === "active";
  applyProgressPayload(activeSession.session?.progress || activeSession.session || {});
  directionSwitchReady.value = false;
  if (interviewStarted.value) {
    statusText.value = `已恢复进行中的面试：${activeRoleLabel.value}${currentKeyword.value ? ` / ${currentKeyword.value}` : ""}`;
  }
}

function restoreActiveVoiceSession(activeSession) {
  const restoredSessionId = activeSession?.session?.session_id;
  if (!restoredSessionId) return;

  voiceSessionId.value = restoredSessionId;
  voiceCurrentKeyword.value = activeSession.keyword || activeSession.session.current_keyword || "";
  voiceActiveRoleLabel.value = activeSession.role_label || activeSession.session.role_label || voiceActiveRoleLabel.value;
  voicePracticeRoleLabel.value = voiceActiveRoleLabel.value;
  voicePracticeMessages.value = (activeSession.messages || []).map((message) => ({
    ...message,
    keyword: activeSession.keyword || message.keyword,
  }));
  voiceCurrentReport.value = activeSession.last_report || null;
  voiceFinalReport.value = activeSession.final_report || null;
  voicePracticeStarted.value = activeSession.status === "active";
  applyVoiceProgressPayload(activeSession.session?.progress || activeSession.session || {});
  const lastAssistant = [...voicePracticeMessages.value].reverse().find((message) => message.role === "assistant");
  voicePracticeQuestion.value = lastAssistant
    ? {
        question: lastAssistant.content,
        topic: voiceCurrentKeyword.value,
        category_label: voiceActiveRoleLabel.value,
      }
    : null;
  if (voicePracticeStarted.value) {
    statusText.value = `已恢复进行中的语音面试：${voiceActiveRoleLabel.value}${voiceCurrentKeyword.value ? ` / ${voiceCurrentKeyword.value}` : ""}`;
  }
}

function normalizeProgressPayload(payload = {}, fallback = {}) {
  const progress = payload.progress || payload || {};
  const planned = Number(progress.planned_questions ?? payload.planned_questions ?? fallback.planned_questions ?? 5);
  const current = Number(progress.current_question_number ?? payload.current_question_number ?? fallback.current_question_number ?? 0);
  const completed = Number(progress.completed_questions ?? payload.tasks_completed ?? fallback.completed_questions ?? 0);
  const currentTurn = Number(progress.current_turn ?? payload.turn_count ?? fallback.current_turn ?? 0);
  const maxTurns = Number(progress.max_turns ?? fallback.max_turns ?? 2);
  return {
    current_question_number: Number.isFinite(current) ? current : 0,
    planned_questions: Number.isFinite(planned) && planned > 0 ? planned : 5,
    completed_questions: Number.isFinite(completed) ? completed : 0,
    current_turn: Number.isFinite(currentTurn) ? currentTurn : 0,
    max_turns: Number.isFinite(maxTurns) && maxTurns > 0 ? maxTurns : 2,
    remaining_questions: Math.max((Number.isFinite(planned) ? planned : 5) - (Number.isFinite(completed) ? completed : 0), 0),
  };
}

function applyProgressPayload(payload = {}) {
  interviewProgress.value = normalizeProgressPayload(payload, interviewProgress.value);
  if (!interviewStarted.value && questionCountOptions.includes(interviewProgress.value.planned_questions)) {
    selectedQuestionCount.value = interviewProgress.value.planned_questions;
  }
}

function applyVoiceProgressPayload(payload = {}) {
  voiceInterviewProgress.value = normalizeProgressPayload(payload, voiceInterviewProgress.value);
}

function updateLocalActiveSession() {
  if (!sessionId.value) {
    userSummary.value = {
      ...userSummary.value,
      active_session: null,
    };
    return;
  }

  userSummary.value = {
    ...userSummary.value,
    latest_focus: currentKeyword.value || userSummary.value.latest_focus,
    latest_role_label: activeRoleLabel.value || userSummary.value.latest_role_label,
    active_session: {
      session: {
        session_id: sessionId.value,
        current_keyword: currentKeyword.value,
        role_label: activeRoleLabel.value,
        turn_count: interviewProgress.value.current_turn,
        tasks_completed: interviewProgress.value.completed_questions,
        planned_questions: interviewProgress.value.planned_questions,
        current_question_number: interviewProgress.value.current_question_number,
        progress: { ...interviewProgress.value },
      },
      messages: messages.value.map((message) => ({ ...message })),
      keyword: currentKeyword.value,
      role_label: activeRoleLabel.value,
      status: interviewStarted.value ? "active" : "ended",
      last_report: currentReport.value,
      final_report: finalReport.value,
      updated_at: new Date().toISOString(),
    },
  };
}

function revokeObjectUrl(url) {
  if (url && url.startsWith("blob:")) {
    URL.revokeObjectURL(url);
  }
}

function resetAvatarEditorState() {
  revokeObjectUrl(avatarSourceUrl.value);
  avatarSourceUrl.value = "";
  avatarPendingName.value = "";
  avatarNaturalSize.width = 0;
  avatarNaturalSize.height = 0;
  avatarCrop.scale = 1;
  avatarCrop.minScale = 1;
  avatarCrop.x = 0;
  avatarCrop.y = 0;
  avatarDrag.active = false;
}

function clearAppliedAvatarPreview() {
  revokeObjectUrl(avatarPreviewUrl.value);
  avatarPreviewUrl.value = "";
}

function clampAvatarCropPosition() {
  const maxOffsetX = Math.max(0, (avatarDisplayWidth.value - avatarEditorSize) / 2);
  const maxOffsetY = Math.max(0, (avatarDisplayHeight.value - avatarEditorSize) / 2);
  avatarCrop.x = Math.min(maxOffsetX, Math.max(-maxOffsetX, avatarCrop.x));
  avatarCrop.y = Math.min(maxOffsetY, Math.max(-maxOffsetY, avatarCrop.y));
}

function setupAvatarCropForImage(width, height) {
  avatarNaturalSize.width = width;
  avatarNaturalSize.height = height;
  const minScale = Math.max(avatarEditorSize / width, avatarEditorSize / height);
  avatarCrop.minScale = minScale;
  avatarCrop.scale = minScale;
  avatarCrop.x = 0;
  avatarCrop.y = 0;
}

function loadImageFromUrl(url) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error("图片加载失败，请更换一张图片重试。"));
    image.src = url;
  });
}

async function prepareAvatarFile(file) {
  if (!file) return;
  if (file.type && !file.type.startsWith("image/")) {
    profileError.value = "请选择图片文件作为头像。";
    return;
  }

  profileError.value = "";
  profileSaved.value = "";
  profileForm.value.remove_avatar = false;
  resetAvatarEditorState();

  const objectUrl = URL.createObjectURL(file);
  avatarSourceUrl.value = objectUrl;
  avatarPendingName.value = file.name || "avatar.png";
  try {
    const image = await loadImageFromUrl(objectUrl);
    setupAvatarCropForImage(image.naturalWidth, image.naturalHeight);
  } catch (error) {
    profileError.value = error.message;
    resetAvatarEditorState();
  }
}

function onAvatarFileChange(event) {
  const file = event.target.files?.[0] || null;
  profileForm.value.avatar = null;
  clearAppliedAvatarPreview();
  prepareAvatarFile(file);
}

function startAvatarDrag(event) {
  if (!avatarSourceUrl.value) return;
  avatarDrag.active = true;
  avatarDrag.startX = event.clientX;
  avatarDrag.startY = event.clientY;
  avatarDrag.originX = avatarCrop.x;
  avatarDrag.originY = avatarCrop.y;
}

function handleAvatarDrag(event) {
  if (!avatarDrag.active) return;
  avatarCrop.x = avatarDrag.originX + (event.clientX - avatarDrag.startX);
  avatarCrop.y = avatarDrag.originY + (event.clientY - avatarDrag.startY);
  clampAvatarCropPosition();
}

function stopAvatarDrag() {
  avatarDrag.active = false;
}

function handleAvatarZoomInput(event) {
  const nextScale = Number(event.target.value);
  avatarCrop.scale = Number.isFinite(nextScale) ? nextScale : avatarCrop.minScale;
  clampAvatarCropPosition();
}

function resetAvatarCrop() {
  if (!avatarNaturalSize.width || !avatarNaturalSize.height) return;
  avatarCrop.scale = avatarCrop.minScale;
  avatarCrop.x = 0;
  avatarCrop.y = 0;
}

function canvasToBlob(canvas, type = "image/png", quality = 0.92) {
  return new Promise((resolve, reject) => {
    canvas.toBlob((blob) => {
      if (blob) resolve(blob);
      else reject(new Error("头像生成失败，请重试。"));
    }, type, quality);
  });
}

async function applyAvatarCrop() {
  if (!avatarSourceUrl.value) return;
  profileError.value = "";
  try {
    const image = await loadImageFromUrl(avatarSourceUrl.value);
    const displayWidth = avatarDisplayWidth.value;
    const displayHeight = avatarDisplayHeight.value;
    const left = (avatarEditorSize - displayWidth) / 2 + avatarCrop.x;
    const top = (avatarEditorSize - displayHeight) / 2 + avatarCrop.y;
    const sourceX = Math.max(0, (-left) / avatarCrop.scale);
    const sourceY = Math.max(0, (-top) / avatarCrop.scale);
    const sourceSize = Math.min(image.naturalWidth - sourceX, image.naturalHeight - sourceY, avatarEditorSize / avatarCrop.scale);

    const canvas = document.createElement("canvas");
    canvas.width = 512;
    canvas.height = 512;
    const context = canvas.getContext("2d");
    if (!context) throw new Error("浏览器当前无法处理头像裁剪。");
    context.drawImage(image, sourceX, sourceY, sourceSize, sourceSize, 0, 0, canvas.width, canvas.height);

    const blob = await canvasToBlob(canvas, "image/png");
    const safeName = (avatarPendingName.value || "avatar").replace(/\.[^.]+$/, "") || "avatar";
    const file = new File([blob], `${safeName}-cropped.png`, { type: "image/png" });
    profileForm.value.avatar = file;
    profileForm.value.remove_avatar = false;
    clearAppliedAvatarPreview();
    avatarPreviewUrl.value = URL.createObjectURL(blob);
    profileSaved.value = "头像裁剪已应用，记得点击保存个人资料。";
  } catch (error) {
    profileError.value = error.message || "头像处理失败，请重试。";
  }
}

function removeCurrentAvatar() {
  profileForm.value.remove_avatar = true;
  profileForm.value.avatar = null;
  profileSaved.value = "";
  clearAppliedAvatarPreview();
  resetAvatarEditorState();
  if (profileFileInputRef.value) {
    profileFileInputRef.value.value = "";
  }
}

function openAvatarFilePicker() {
  profileFileInputRef.value?.click();
}

function resetInterviewState() {
  stopAssistantPlayback();
  stopVideoPolling();
  if (speechRecognitionRef.value && isRecording.value) {
    try {
      speechRecognitionRef.value.stop();
    } catch {}
  }
  if (mediaRecorderRef.value && isRecording.value) {
    mediaRecorderRef.value.onstop = null;
    mediaRecorderRef.value.stop();
  }
  if (mediaStreamRef.value) {
    mediaStreamRef.value.getTracks().forEach((track) => track.stop());
  }
  stopVoiceAnalysisTimer();
  mediaRecorderRef.value = null;
  mediaStreamRef.value = null;
  recordedChunksRef.value = [];
  voiceTranscriptDraft.value = "";
  voiceTranscriptSubmitting.value = false;
  voicePracticeStarted.value = false;
  voicePracticeRole.value = "";
  voicePracticeRoleLabel.value = "";
  voicePracticeQuestion.value = null;
  voicePracticeMessages.value = [];
  voicePracticeEvaluation.value = null;
  voiceSessionId.value = "";
  voiceCurrentKeyword.value = "";
  voiceActiveRoleLabel.value = "语音面试";
  voiceCurrentReport.value = null;
  voiceFinalReport.value = null;
  voiceLastFeedbackTasks.value = [];
  voiceInterviewProgress.value = {
    current_question_number: 0,
    planned_questions: selectedQuestionCount.value,
    completed_questions: 0,
    current_turn: 0,
    max_turns: 2,
    remaining_questions: selectedQuestionCount.value,
  };
  showTranscriptEditDialog.value = false;
  transcriptEditText.value = "";
  transcriptEditCallback.value = null;
  isRecording.value = false;
  voiceBusy.value = false;
  sessionId.value = "";
  currentKeyword.value = "";
  messages.value = [];
  inputText.value = "";
  currentReport.value = null;
  finalReport.value = null;
  lastCompletedSessionId.value = "";
  selectedHistoryRecord.value = null;
  lastFeedbackTasks.value = [];
  showDetailedReport.value = false;
  trainingHistory.value = [];
  practiceSourceSession.value = null;
  practiceTrainingPlan.value = [];
  practiceEvaluations.value = {};
  practiceEvaluationBusy.value = {};
  practiceRole.value = "";
  interviewProgress.value = {
    current_question_number: 0,
    planned_questions: selectedQuestionCount.value,
    completed_questions: 0,
    current_turn: 0,
    max_turns: 2,
    remaining_questions: selectedQuestionCount.value,
  };
  interviewStarted.value = false;
  directionSwitchReady.value = false;
  messageScrollValue.value = 0;
  messageScrollMax.value = 0;
  historyError.value = "";
  currentPage.value = "home";
  videoEnabled.value = false;
  interviewerVideoUrl.value = "";
  popupVideoUrl.value = "";
  currentlyPlayingVideoUrl.value = "";
  videoGenerationStatus.value = "idle";
  pendingVideoId.value = "";
  videoErrorMessage.value = "";
  if (userSummary.value) {
    userSummary.value = {
      ...userSummary.value,
      active_session: null,
      active_voice_session: null,
    };
  }
}

function pushAssistantMessage(content, meta = {}, options = {}) {
  messages.value.push({
    role: "assistant",
    content,
    ...meta,
  });
  if (options.speak !== false) {
    if (videoEnabled.value) {
      generateInterviewerVideo(content);
    } else {
      speakAssistantMessage(content);
    }
  }
}

function pushUserMessage(content) {
  messages.value.push({
    role: "user",
    content,
  });
}

async function applyVoiceInterviewReply(data) {
  applyVoiceProgressPayload(data.progress || data.session || {});
  if (data.status === "completed") {
    if (data.report) voiceCurrentReport.value = data.report;
    pushVoicePracticeMessage(
      data.notice || "这道题我们先到这里。你已经完成本轮语音面试，接下来我会生成综合反馈。",
      "assistant",
      { speak: false }
    );
    const completedTotal = voiceInterviewProgress.value?.planned_questions || selectedQuestionCount.value;
    statusText.value = `本轮语音面试 ${completedTotal} 道题已完成，正在生成综合总结...`;
    await wait(1200);
    await finishVoicePracticeSession();
    return;
  }

  if (data.status === "switched") {
    if (data.report) voiceCurrentReport.value = data.report;
    voiceCurrentKeyword.value = data.keyword;
    voiceActiveRoleLabel.value = data.role_label || voiceActiveRoleLabel.value;
    voicePracticeQuestion.value = {
      question: data.question,
      topic: data.keyword,
      category_label: voiceActiveRoleLabel.value,
    };
    pushVoicePracticeMessage(`${data.notice}\n${data.question}`, "assistant");
    statusText.value = `语音面试已切换新的知识方向：${data.keyword}`;
    return;
  }

  pushVoicePracticeMessage(data.reply, "assistant");
  statusText.value = "语音面试进行中，AI 正在围绕当前回答做延伸追问";
}

async function finishVoicePracticeSession() {
  if (!voiceSessionId.value) return;
  stopAssistantPlayback();
  cancelVoiceRecordingForManualSend();
  interviewPendingAction.value = "end";
  busy.value = true;
  const completedSessionId = voiceSessionId.value;
  try {
    const data = await api(`/api/session/${voiceSessionId.value}/end/`, {
      method: "POST",
      body: JSON.stringify({}),
    });
    if (data.last_report) voiceCurrentReport.value = data.last_report;
    voiceFinalReport.value = data.final_report;
    voiceLastFeedbackTasks.value = Array.isArray(data.tasks) ? data.tasks : [];

    currentReport.value = voiceCurrentReport.value;
    finalReport.value = voiceFinalReport.value;
    lastFeedbackTasks.value = voiceLastFeedbackTasks.value;
    lastCompletedSessionId.value = completedSessionId;
    selectedHistoryRecord.value = null;
    activeRoleLabel.value = voiceActiveRoleLabel.value || activeRoleLabel.value;
    currentKeyword.value = voiceCurrentKeyword.value || currentKeyword.value;

    voicePracticeStarted.value = false;
    voiceSessionId.value = "";
    voiceCurrentKeyword.value = "";
    voicePracticeQuestion.value = null;
    voicePracticeEvaluation.value = null;
    voiceTranscriptDraft.value = "";
    voiceTranscriptSubmitting.value = false;
    currentPage.value = "feedback";
    statusText.value = data.final_report
      ? "语音面试结束，已生成综合总结"
      : "语音面试结束，没有形成有效记录";
    await loadCurrentUser({ restoreSession: false });
  } catch (error) {
    statusText.value = `语音面试结束失败：${error.message}`;
  } finally {
    busy.value = false;
    voiceBusy.value = false;
    interviewPendingAction.value = "";
  }
}

async function applyInterviewReply(data) {
  applyProgressPayload(data.progress || data.session || {});
  if (data.status === "completed") {
    if (data.report) currentReport.value = data.report;
    pushAssistantMessage(data.notice || "这道题我们先到这里。你已经完成本轮面试，接下来我会生成综合反馈。", {
      keyword: currentKeyword.value,
    }, { speak: false });
    const completedTotal = interviewProgress.value?.planned_questions || selectedQuestionCount.value;
    directionSwitchReady.value = false;
    statusText.value = `本轮 ${completedTotal} 道题已完成，正在生成综合总结...`;
    updateLocalActiveSession();
    await scrollMessagesToBottom("smooth");
    await wait(1200);
    await endInterview();
    return;
  }

  if (data.status === "switched") {
    if (data.report) currentReport.value = data.report;
    currentKeyword.value = data.keyword;
    activeRoleLabel.value = data.role_label || activeRoleLabel.value;
    pushAssistantMessage(`${data.notice}\n${data.question}`, { keyword: data.keyword });
    statusText.value = `已切换新的知识方向：${data.keyword}`;
    directionSwitchReady.value = false;
    updateLocalActiveSession();
    return;
  }

  pushAssistantMessage(data.reply, { keyword: currentKeyword.value });
  directionSwitchReady.value = Boolean(data.question_complete);
  statusText.value = "面试进行中，AI 正在围绕当前回答做延伸追问";
  updateLocalActiveSession();
}

async function startVoiceRecording() {
  if (!voiceSupported.value) {
    statusText.value = "当前浏览器不支持录音，请改用文字回答。";
    return;
  }
  const canRecord = isImmersivePage.value ? voicePracticeStarted.value : interviewStarted.value;
  if (!canRecord || busy.value || voiceBusy.value) return;
  stopAssistantPlayback();

  if (browserSpeechSupported.value && speechRecognitionRef.value) {
    try {
      startVoiceAnalysisTimer();
      voiceTranscriptDraft.value = "";
      voiceTranscriptSubmitting.value = false;
      speechRecognitionStopRequested.value = false;
      speechRecognitionSuppressSubmit.value = false;
      inputText.value = "";
      speechRecognitionRef.value.start();
      isRecording.value = true;
      statusText.value = "正在语音识别，请自然作答。";
    } catch (error) {
      stopVoiceAnalysisTimer();
      statusText.value = `无法开始语音识别：${error.message || error}`;
    }
    return;
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
      },
    });
    const mimeType = pickRecorderMimeType();
    const recorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);

    mediaStreamRef.value = stream;
    mediaRecorderRef.value = recorder;
    recordedChunksRef.value = [];

    recorder.ondataavailable = (event) => {
      if (event.data && event.data.size > 0) {
        recordedChunksRef.value.push(event.data);
      }
    };

    recorder.onstop = async () => {
      const blob = new Blob(recordedChunksRef.value, {
        type: recorder.mimeType || mimeType || "audio/webm",
      });
      recordedChunksRef.value = [];
      mediaRecorderRef.value = null;
      isRecording.value = false;
      stopVoiceAnalysisTimer();
      if (mediaStreamRef.value) {
        mediaStreamRef.value.getTracks().forEach((track) => track.stop());
        mediaStreamRef.value = null;
      }
      if (blob.size > 0) {
        await sendVoiceMessage(blob);
      }
    };

    recorder.start();
    startVoiceAnalysisTimer();
    isRecording.value = true;
    statusText.value = "正在录音，再次点击即可结束并发送语音回答。";
  } catch (error) {
    stopVoiceAnalysisTimer();
    statusText.value = `无法开始录音：${error.message || error}`;
  }
}

function stopVoiceRecording() {
  if (browserSpeechSupported.value && speechRecognitionRef.value) {
    speechRecognitionStopRequested.value = true;
    isRecording.value = false;
    stopVoiceAnalysisTimer();
    speechRecognitionRef.value.stop();
    statusText.value = "正在结束语音识别...";
    return;
  }
  if (!mediaRecorderRef.value || !isRecording.value) return;
  statusText.value = "录音结束，正在识别语音内容...";
  stopVoiceAnalysisTimer();
  mediaRecorderRef.value.stop();
}

function cancelVoiceRecordingForManualSend() {
  if (!isRecording.value) return;
  stopVoiceAnalysisTimer();
  if (browserSpeechSupported.value && speechRecognitionRef.value) {
    speechRecognitionSuppressSubmit.value = true;
    speechRecognitionStopRequested.value = true;
    isRecording.value = false;
    try {
      speechRecognitionRef.value.stop();
    } catch {}
    return;
  }
  if (mediaRecorderRef.value) {
    mediaRecorderRef.value.onstop = null;
    try {
      mediaRecorderRef.value.stop();
    } catch {}
    mediaRecorderRef.value = null;
  }
  if (mediaStreamRef.value) {
    mediaStreamRef.value.getTracks().forEach((track) => track.stop());
    mediaStreamRef.value = null;
  }
  recordedChunksRef.value = [];
  isRecording.value = false;
}

async function submitTranscriptText(transcript) {
  const cleanText = String(transcript || "").trim();
  if (!cleanText) return;

  if (isImmersivePage.value) {
    voiceTranscriptDraft.value = "";
    await submitVoicePracticeAnswer(cleanText);
    return;
  }

  if (!sessionId.value) return;

  openTranscriptEditDialog(cleanText, async (confirmedText) => {
    const finalText = String(confirmedText || "").trim();
    if (!finalText) return;
    voiceTranscriptDraft.value = "";
    await submitEditedTranscript(finalText);
  });
}

function openTranscriptEditDialog(text, onConfirm) {
  transcriptEditText.value = text;
  showTranscriptEditDialog.value = true;
  transcriptEditCallback.value = onConfirm;
}

async function confirmTranscriptEdit() {
  const text = String(transcriptEditText.value || "").trim();
  if (!text) return;

  const callback = transcriptEditCallback.value;
  showTranscriptEditDialog.value = false;
  transcriptEditText.value = "";
  transcriptEditCallback.value = null;

  if (callback) {
    await callback(text);
  }
}

function cancelTranscriptEdit() {
  showTranscriptEditDialog.value = false;
  transcriptEditText.value = "";
  transcriptEditCallback.value = null;
  voiceBusy.value = false;
}

async function sendVoiceMessage(blob) {
  if (!blob) return;
  if (!isImmersivePage.value && !sessionId.value) return;
  if (isImmersivePage.value && !voicePracticeStarted.value) return;

  busy.value = true;
  voiceBusy.value = true;
  try {
    const formData = new FormData();
    const mimeType = blob.type || "audio/webm";
    const extension = audioExtensionFromMimeType(mimeType);
    formData.append("audio", blob, `interview-answer.${extension}`);

    const endpoint = isImmersivePage.value ? "/api/voice/transcribe/" : `/api/session/${sessionId.value}/voice-transcribe/`;
    const data = await api(endpoint, {
      method: "POST",
      body: formData,
    });

    if (data.transcript) {
      if (isImmersivePage.value) {
        await submitVoicePracticeAnswer(data.transcript);
        return;
      }
      openTranscriptEditDialog(data.transcript, async (confirmedText) => {
        await submitEditedTranscript(confirmedText);
      });
    }
  } catch (error) {
    statusText.value = `语音识别失败：${error.message}`;
  } finally {
    busy.value = false;
    voiceBusy.value = false;
  }
}

async function submitEditedTranscript(text) {
  const cleanText = String(text || "").trim();
  if (!cleanText) return;
  if (isImmersivePage.value) {
    await submitVoicePracticeAnswer(cleanText);
    return;
  }
  if (!sessionId.value) return;

  stopAssistantPlayback();
  voiceTranscriptSubmitting.value = true;
  busy.value = true;
  voiceBusy.value = true;
  pushUserMessage(cleanText);
  inputText.value = "";
  try {
    const data = await api(`/api/session/${sessionId.value}/voice-message/`, {
      method: "POST",
      body: JSON.stringify({ message: cleanText }),
    });
    await applyInterviewReply(data);
  } catch (error) {
    statusText.value = `语音回答提交失败：${error.message}`;
  } finally {
    busy.value = false;
    voiceBusy.value = false;
    voiceTranscriptSubmitting.value = false;
  }
}

function toggleTts() {
  if (!ttsSupported.value) return;
  ttsEnabled.value = !ttsEnabled.value;
  if (!ttsEnabled.value) {
    stopAssistantPlayback();
  }
}

async function checkHealth() {
  try {
    const data = await api("/api/health/");
    collectionCount.value = data.collection_count;
    availableRoles.value = data.roles || [];
    syncTargetRoleToBackendRole();
    statusText.value = `后端已连接，题库共 ${data.collection_count} 条`;
  } catch (error) {
    statusText.value = `后端连接失败：${error.message}`;
  }
}

async function loadCurrentUser(options = {}) {
  authReady.value = false;
  try {
    const data = await api("/api/auth/me/");
    applyAuthContext(data, options);
  } catch {
    currentUser.value = null;
    userSummary.value = {
      completed_sessions: 0,
      average_score: null,
      recent_learning_minutes: 0,
      question_practice_count: 0,
      recent_sessions: [],
      study_activities: [],
      active_session: null,
      active_voice_session: null,
      latest_focus: "",
      latest_role_label: "",
      latest_activity_at: "",
    };
    studyActivities.value = [];
  } finally {
    authReady.value = true;
  }
}

async function loadGrowthInsights() {
  if (!isLoggedIn.value) return;
  try {
    const data = await api("/api/growth/insights/");
    growthInsights.value = data?.insights || growthInsights.value;
    await nextTick();
    updateWeaknessScrollMetrics();
    updateSidebarFocusScrollMetrics();
  } catch (error) {
    statusText.value = `成长数据加载失败：${error.message}`;
  }
}

function selectPracticeDirection(direction) {
  practiceDirection.value = String(direction || "").trim();
  currentPage.value = "practice";
}

async function generateTargetedPractice(options = {}) {
  const fallbackDirection =
    practiceDirectionOptions.value[0] || selectedRoleMeta.value?.label || activeRoleLabel.value || "计算机基础";
  const direction = String(options.direction ?? practiceDirection.value ?? fallbackDirection).trim();
  const sourceSessionId = String(options.sessionId || "").trim();
  if (!direction && !sourceSessionId) return;

  practiceBusy.value = true;
  practiceError.value = "";
  try {
    const data = await api("/api/practice/generate/", {
      method: "POST",
      body: JSON.stringify({
        role: selectedRole.value,
        direction,
        weaknesses: [...roleTrainingDirections.value, ...growthTopWeaknesses.value].slice(0, 10),
        question_count: practiceQuestionCount.value,
        session_id: sourceSessionId,
      }),
    });
    practiceDirection.value = data.direction || direction;
    practiceQuestions.value = data.questions || [];
    practiceAnswers.value = {};
    practiceRevealed.value = {};
    practiceSourceSession.value = data.source_session || null;
    practiceTrainingPlan.value = data.training_plan || [];
    practiceEvaluations.value = {};
    practiceEvaluationBusy.value = {};
    practiceRole.value = data.role || selectedRole.value;
    currentPage.value = "practice";
    statusText.value = `已生成 ${practiceQuestions.value.length} 道专项练习题：${practiceDirection.value}`;
  } catch (error) {
    practiceError.value = error.message;
    statusText.value = `专项练习生成失败：${error.message}`;
  } finally {
    practiceBusy.value = false;
  }
}

function resetPracticeBoard() {
  practiceQuestions.value = [];
  practiceAnswers.value = {};
  practiceRevealed.value = {};
  practiceSourceSession.value = null;
  practiceTrainingPlan.value = [];
  practiceEvaluations.value = {};
  practiceEvaluationBusy.value = {};
  practiceError.value = "";
  practiceRole.value = "";
}

async function generatePracticeFromFeedback() {
  const sourceSessionId = feedbackSourceSessionId.value;
  const direction =
    sourceSessionId ? "" : weakestFeedbackDimension.value?.label || currentKeyword.value || growthModulePlan.value?.target || "";
  await generateTargetedPractice({
    sessionId: sourceSessionId,
    direction,
  });
}

async function generatePracticeFromHistoryRecord(record) {
  if (!record?.session_id) return;
  await generateTargetedPractice({
    sessionId: record.session_id,
    direction: "",
  });
}

function practiceEvaluationTone(evaluation) {
  const score = safeNumber(evaluation?.score_total);
  if (score == null) return "watch";
  if (score >= 85) return "strong";
  if (score >= 70) return "good";
  if (score >= 60) return "watch";
  return "risk";
}

async function evaluatePracticeAnswer(question) {
  const answer = String(practiceAnswers.value[question.id] || "").trim();
  if (!answer) {
    practiceError.value = "请先写下答案，再进行评价。";
    return;
  }

  practiceError.value = "";
  practiceEvaluationBusy.value = {
    ...practiceEvaluationBusy.value,
    [question.id]: true,
  };
  try {
    const data = await api("/api/practice/evaluate/", {
      method: "POST",
      body: JSON.stringify({
        role: practiceRole.value || selectedRole.value,
        question,
        answer,
      }),
    });
    practiceEvaluations.value = {
      ...practiceEvaluations.value,
      [question.id]: data.evaluation || {},
    };
    statusText.value = `已完成第 ${practiceQuestions.value.findIndex((item) => item.id === question.id) + 1} 题评价`;
  } catch (error) {
    practiceError.value = error.message;
    statusText.value = `答案评价失败：${error.message}`;
  } finally {
    practiceEvaluationBusy.value = {
      ...practiceEvaluationBusy.value,
      [question.id]: false,
    };
  }
}

function togglePracticeReference(questionId) {
  practiceRevealed.value = {
    ...practiceRevealed.value,
    [questionId]: !practiceRevealed.value[questionId],
  };
}

function applyQuestionBankPayload(data = {}) {
  questionBankQuestions.value = data.questions || [];
  questionBankRecords.value = data.records || {};
  questionBankRole.value = data.role || selectedRole.value;
  questionBankRoleLabel.value = data.role_label || selectedRoleMeta.value?.label || activeRoleLabel.value;
  questionBankTopics.value = data.topics || [];
  questionBankProgress.value = data.progress || { total: questionBankQuestions.value.length, attempted: 0, evaluated: 0, average_score: null };
  const answers = {};
  for (const question of questionBankQuestions.value) {
    const record = questionBankRecords.value[question.id];
    answers[question.id] = questionBankAnswers.value[question.id] ?? record?.answer ?? "";
  }
  questionBankAnswers.value = answers;
}

async function loadQuestionBank() {
  if (!isLoggedIn.value) return;
  questionBankBusy.value = true;
  questionBankError.value = "";
  try {
    const data = await api("/api/question-bank/list/", {
      method: "POST",
      body: JSON.stringify({
        role: selectedRole.value,
        topics: roleTrainingDirections.value,
      }),
    });
    applyQuestionBankPayload(data);
    statusText.value = `已加载 ${data.total || 0} 道题库题目`;
  } catch (error) {
    questionBankError.value = error.message;
    statusText.value = `题库加载失败：${error.message}`;
  } finally {
    questionBankBusy.value = false;
  }
}

function toggleQuestionBankReference(questionId) {
  questionBankRevealed.value = {
    ...questionBankRevealed.value,
    [questionId]: !questionBankRevealed.value[questionId],
  };
}

async function evaluateQuestionBankAnswer(question) {
  const answer = String(questionBankAnswers.value[question.id] || "").trim();
  if (!answer) {
    questionBankError.value = "请先写下答案，再进行评分。";
    return;
  }
  questionBankError.value = "";
  questionBankEvaluationBusy.value = {
    ...questionBankEvaluationBusy.value,
    [question.id]: true,
  };
  try {
    const data = await api("/api/question-bank/evaluate/", {
      method: "POST",
      body: JSON.stringify({
        role: questionBankRole.value || selectedRole.value,
        question,
        answer,
      }),
    });
    questionBankRecords.value = {
      ...questionBankRecords.value,
      [question.id]: data.record,
    };
    const records = Object.values(questionBankRecords.value || {});
    const evaluated = records.filter((record) => record?.score_total != null);
    const average = evaluated.length
      ? Math.round((evaluated.reduce((sum, record) => sum + Number(record.score_total || 0), 0) / evaluated.length) * 10) / 10
      : null;
    questionBankProgress.value = {
      total: questionBankQuestions.value.length,
      attempted: records.length,
      evaluated: evaluated.length,
      average_score: average,
    };
    if (data.summary) userSummary.value = data.summary;
    statusText.value = `题库第 ${questionBankQuestions.value.findIndex((item) => item.id === question.id) + 1} 题已评分并保存`;
  } catch (error) {
    questionBankError.value = error.message;
    statusText.value = `刷题评分失败：${error.message}`;
  } finally {
    questionBankEvaluationBusy.value = {
      ...questionBankEvaluationBusy.value,
      [question.id]: false,
    };
  }
}

async function loadTrainingHistory(options = {}) {
  if (!isLoggedIn.value || historyBusy.value) return;
  historyBusy.value = true;
  historyError.value = "";
  try {
    const data = await api("/api/session/history/");
    trainingHistory.value = data?.history || [];
    if (options.selectFirst !== false && !selectedHistoryRecord.value && trainingHistory.value.length) {
      await openHistoryRecord(trainingHistory.value[0].session_id);
    }
  } catch (error) {
    historyError.value = error.message;
    statusText.value = `历史记录加载失败：${error.message}`;
  } finally {
    historyBusy.value = false;
  }
}

async function openHistoryRecord(historySessionId) {
  if (!historySessionId) return;
  historyBusy.value = true;
  historyError.value = "";
  try {
    selectedHistoryRecord.value = await api(`/api/session/history/${historySessionId}/`);
    currentReport.value = selectedHistoryRecord.value.last_report || null;
    finalReport.value = selectedHistoryRecord.value.final_report || null;
    lastFeedbackTasks.value = selectedHistoryRecord.value.tasks || [];
    activeRoleLabel.value = selectedHistoryRecord.value.role_label || activeRoleLabel.value;
    currentKeyword.value = selectedHistoryRecord.value.current_keyword || currentKeyword.value;
    currentPage.value = "feedback";
  } catch (error) {
    historyError.value = error.message;
    statusText.value = `历史详情加载失败：${error.message}`;
  } finally {
    historyBusy.value = false;
  }
}

async function returnToHistoryList() {
  currentReport.value = null;
  finalReport.value = null;
  selectedHistoryRecord.value = null;
  lastFeedbackTasks.value = [];
  showDetailedReport.value = false;
  await loadTrainingHistory({ selectFirst: false });
}

async function submitAuth() {
  authBusy.value = true;
  authError.value = "";
  try {
    const endpoint = authMode.value === "login" ? "/api/auth/login/" : "/api/auth/register/";
    const data = await api(endpoint, {
      method: "POST",
      body: JSON.stringify(authForm.value),
    });
    resetInterviewState();
    applyAuthContext(data);
    authForm.value = { username: "", password: "", display_name: "" };
    statusText.value = `欢迎回来，${data.user.display_name || data.user.username}`;
  } catch (error) {
    authError.value = error.message;
  } finally {
    authBusy.value = false;
  }
}

async function logoutUser() {
  try {
    await api("/api/auth/logout/", {
      method: "POST",
      body: JSON.stringify({}),
    });
  } finally {
    showProfilePanel.value = false;
    currentUser.value = null;
    userSummary.value = {
      completed_sessions: 0,
      average_score: null,
      recent_learning_minutes: 0,
      question_practice_count: 0,
      recent_sessions: [],
      study_activities: [],
      active_session: null,
      active_voice_session: null,
      latest_focus: "",
      latest_role_label: "",
      latest_activity_at: "",
    };
    studyActivities.value = [];
    authMode.value = "login";
    resumeData.value = createEmptyResumeData();
    resumeRawText.value = "";
    resumeUploadedFileName.value = "";
    selectedResumeTemplate.value = "classic";
    resumeEditMode.value = true;
    lastFeedbackTasks.value = [];
    showDetailedReport.value = false;
    resetInterviewState();
  }
}

async function saveProfile() {
  profileBusy.value = true;
  profileError.value = "";
  profileSaved.value = "";
  try {
    if (avatarSourceUrl.value && !profileForm.value.avatar && !profileForm.value.remove_avatar) {
      throw new Error("请先在头像编辑区点击“应用头像”，再保存个人资料。");
    }
    const formData = new FormData();
    formData.append("display_name", profileForm.value.display_name || "");
    formData.append("bio", profileForm.value.bio || "");
    if (profileForm.value.remove_avatar) {
      formData.append("remove_avatar", "true");
    }
    if (profileForm.value.avatar) {
      formData.append("avatar", profileForm.value.avatar);
    }

    const data = await api("/api/auth/profile/", {
      method: "POST",
      body: formData,
    });
    applyAuthContext(data, { restoreSession: false });
    resetAvatarEditorState();
    clearAppliedAvatarPreview();
    if (profileFileInputRef.value) {
      profileFileInputRef.value.value = "";
    }
    profileSaved.value = "个人信息已更新。";
  } catch (error) {
    profileError.value = error.message;
  } finally {
    profileBusy.value = false;
  }
}

function openProfilePanel() {
  profileError.value = "";
  profileSaved.value = "";
  resetAvatarEditorState();
  clearAppliedAvatarPreview();
  profileForm.value = {
    display_name: currentUser.value?.display_name || "",
    bio: currentUser.value?.bio || "",
    avatar: null,
    remove_avatar: false,
  };
  showProfilePanel.value = true;
}

function closeProfilePanel() {
  resetAvatarEditorState();
  clearAppliedAvatarPreview();
  showProfilePanel.value = false;
}

async function startInterview() {
  stopAssistantPlayback();
  interviewPendingAction.value = interviewStarted.value ? "restart" : "start";
  busy.value = true;
  finalReport.value = null;
  currentReport.value = null;
  directionSwitchReady.value = false;
  messages.value = [];
  lastFeedbackTasks.value = [];
  showDetailedReport.value = false;
  if (!isImmersivePage.value) {
    currentPage.value = "interview";
  }
  try {
    const data = await api("/api/session/start/", {
      method: "POST",
      body: JSON.stringify({
        role: effectiveInterviewRoleId.value,
        question_count: selectedQuestionCount.value,
        focus_topics: roleTrainingDirections.value,
        target_role_label: selectedTargetRoleMeta.value?.label,
        resume_context: resumeContextText.value,
      }),
    });
    interviewStarted.value = true;
    sessionId.value = data.session.session_id;
    currentKeyword.value = data.keyword;
    applyProgressPayload(data.progress || data.session || {});
    activeRoleLabel.value = data.role_label || selectedRoleMeta.value?.label || activeRoleLabel.value;
    pushAssistantMessage(data.question, { keyword: data.keyword });
    statusText.value = `面试进行中，当前岗位：${activeRoleLabel.value}，知识点：${data.keyword}`;
    updateLocalActiveSession();
  } catch (error) {
    statusText.value = `启动失败：${error.message}`;
  } finally {
    busy.value = false;
    interviewPendingAction.value = "";
  }
}

async function sendMessage() {
  if (!canSend.value) return;
  cancelVoiceRecordingForManualSend();
  stopAssistantPlayback();
  const message = inputText.value.trim();
  inputText.value = "";
  interviewPendingAction.value = "message";
  busy.value = true;
  pushUserMessage(message);

  try {
    const data = await api(`/api/session/${sessionId.value}/message/`, {
      method: "POST",
      body: JSON.stringify({ message }),
    });
    await applyInterviewReply(data);
  } catch (error) {
    statusText.value = `提交失败：${error.message}`;
  } finally {
    busy.value = false;
    interviewPendingAction.value = "";
  }
}

async function nextQuestion() {
  if (!sessionId.value) return;
  stopAssistantPlayback();
  interviewPendingAction.value = "next";
  busy.value = true;
  try {
    const data = await api(`/api/session/${sessionId.value}/next/`, {
      method: "POST",
      body: JSON.stringify({}),
    });
    if (data.status === "completed") {
      await applyInterviewReply(data);
      return;
    }
    if (data.report) currentReport.value = data.report;
    currentKeyword.value = data.keyword;
    applyProgressPayload(data.progress || data.session || {});
    activeRoleLabel.value = data.role_label || activeRoleLabel.value;
    pushAssistantMessage(`我们进入下一题。\n${data.question}`, { keyword: data.keyword });
    directionSwitchReady.value = false;
    statusText.value = `已切换新的知识方向：${data.keyword}`;
    updateLocalActiveSession();
  } catch (error) {
    statusText.value = `切题失败：${error.message}`;
  } finally {
    busy.value = false;
    interviewPendingAction.value = "";
  }
}

async function endInterview() {
  if (!sessionId.value) return;
  stopAssistantPlayback();
  interviewPendingAction.value = "end";
  busy.value = true;
  const completedSessionId = sessionId.value;
  try {
    const data = await api(`/api/session/${sessionId.value}/end/`, {
      method: "POST",
      body: JSON.stringify({}),
    });
    if (data.last_report) currentReport.value = data.last_report;
    finalReport.value = data.final_report;
    lastFeedbackTasks.value = Array.isArray(data.tasks) ? data.tasks : [];
    applyProgressPayload({
      ...interviewProgress.value,
      completed_questions: data.tasks_completed ?? interviewProgress.value.completed_questions,
      current_turn: 0,
    });
    interviewStarted.value = false;
    sessionId.value = "";
    lastCompletedSessionId.value = completedSessionId;
    directionSwitchReady.value = false;
    messages.value = [];
    inputText.value = "";
    voiceTranscriptDraft.value = "";
    voiceTranscriptSubmitting.value = false;
    messageScrollValue.value = 0;
    messageScrollMax.value = 0;
    currentPage.value = "feedback";
    statusText.value = data.final_report
      ? "面试结束，已生成综合总结"
      : "面试结束，没有形成有效记录";
    await loadCurrentUser({ restoreSession: false });
  } catch (error) {
    statusText.value = `结束失败：${error.message}`;
  } finally {
    busy.value = false;
    interviewPendingAction.value = "";
  }
}

onMounted(async () => {
  const SpeechRecognitionCtor =
    typeof window !== "undefined"
      ? window.SpeechRecognition || window.webkitSpeechRecognition || null
      : null;
  browserSpeechSupported.value = Boolean(SpeechRecognitionCtor);
  if (SpeechRecognitionCtor) {
    const recognition = new SpeechRecognitionCtor();
    recognition.lang = "zh-CN";
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.onresult = (event) => {
      const transcript = Array.from(event.results)
        .map((result) => result[0]?.transcript || "")
        .join("")
        .trim();
      if (!transcript) return;
      voiceTranscriptDraft.value = transcript;
      inputText.value = transcript;
      statusText.value = event.results[event.results.length - 1]?.isFinal
        ? "已识别到语音内容，继续说或点击结束录音发送。"
        : "正在实时识别语音内容...";
    };
    recognition.onerror = (event) => {
      isRecording.value = false;
      stopVoiceAnalysisTimer();
      speechRecognitionStopRequested.value = true;
      voiceBusy.value = false;
      statusText.value = `语音识别失败：${event.error || "未知错误"}`;
    };
    recognition.onend = async () => {
      const draft = voiceTranscriptDraft.value.trim();
      if (isRecording.value && !speechRecognitionStopRequested.value) {
        try {
          recognition.start();
          return;
        } catch {}
      }
      stopVoiceAnalysisTimer();
      const shouldSubmit =
        speechRecognitionStopRequested.value &&
        !speechRecognitionSuppressSubmit.value &&
        Boolean(draft) &&
        !voiceTranscriptSubmitting.value &&
        !busy.value &&
        !voiceBusy.value;
      isRecording.value = false;
      speechRecognitionStopRequested.value = false;
      speechRecognitionSuppressSubmit.value = false;
      if (shouldSubmit) {
        await submitTranscriptText(draft);
        return;
      }
      if (!draft) {
        statusText.value = "没有识别到清晰语音，可以再试一次或直接输入文字。";
      }
    };
    speechRecognitionRef.value = recognition;
  }

  window.addEventListener("resize", updateMessageScrollMetrics);
  window.addEventListener("resize", updateWeaknessScrollMetrics);
  window.addEventListener("resize", updateSidebarFocusScrollMetrics);
  window.addEventListener("mousemove", handleWindowMouseMove);
  window.addEventListener("mouseup", handleWindowMouseUp);
  window.addEventListener("keydown", handleImmersiveKeydown);
  voiceSupported.value =
    browserSpeechSupported.value ||
    (typeof navigator !== "undefined" &&
      Boolean(navigator.mediaDevices?.getUserMedia) &&
      typeof MediaRecorder !== "undefined");
  ttsSupported.value = typeof window !== "undefined" && typeof Audio !== "undefined";
  if (ttsSupported.value) {
    loadSpeechVoices();
    window.speechSynthesis.onvoiceschanged = loadSpeechVoices;
  }
  await checkHealth();
  await loadCurrentUser();
  await loadGrowthInsights();
});

onBeforeUnmount(() => {
  stopAssistantPlayback();
  stopVideoPolling();
  stopVoiceAnalysisTimer();
  if (speechRecognitionRef.value) {
    speechRecognitionRef.value.onresult = null;
    speechRecognitionRef.value.onerror = null;
    speechRecognitionRef.value.onend = null;
    try {
      speechRecognitionRef.value.stop();
    } catch {}
  }
  window.removeEventListener("resize", updateMessageScrollMetrics);
  window.removeEventListener("resize", updateWeaknessScrollMetrics);
  window.removeEventListener("resize", updateSidebarFocusScrollMetrics);
  window.removeEventListener("mousemove", handleWindowMouseMove);
  window.removeEventListener("mouseup", handleWindowMouseUp);
  window.removeEventListener("keydown", handleImmersiveKeydown);
  if (ttsSupported.value && typeof window !== "undefined" && "speechSynthesis" in window) {
    window.speechSynthesis.onvoiceschanged = null;
  }
});

watch(
  () => messages.value.length,
  async (newLength, oldLength) => {
    if (newLength <= oldLength) return;
    await scrollMessagesToBottom(oldLength === 0 ? "auto" : "smooth");
  }
);

watch(
  () => showInterviewerThinking.value,
  async (visible) => {
    if (!visible) return;
    await nextTick();
    await scrollMessagesToBottom("smooth");
  }
);

watch(
  () => selectedTargetRole.value,
  () => {
    syncTargetRoleToBackendRole();
  }
);

watch(
  () => currentPage.value,
  async (newPage, oldPage) => {
    if (oldPage && newPage !== oldPage && newPage !== "immersive") {
      stopAssistantPlayback();
    }
    if (currentPage.value === "growth") {
      await loadGrowthInsights();
    }
    if (currentPage.value === "practice") {
      await loadGrowthInsights();
      await loadTrainingHistory({ selectFirst: false });
    }
    if (currentPage.value === "bank") {
      await loadQuestionBank();
    }
    if (currentPage.value === "feedback") {
      await loadTrainingHistory({ selectFirst: false });
    }
    if (currentPage.value === "resume") {
      await loadResumeProfile();
    }
    if (currentPage.value === "immersive") {
      enableTtsForImmersiveMode();
    }
    if (currentPage.value === "interview") {
      await scrollMessagesToBottom("auto");
    }
    if (currentPage.value === "home") {
      await loadStudyActivities();
      maybePromptLearningPlanDialog();
    }
    updateMessageScrollMetrics();
  }
);
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand-lockup">
        <img class="brand-mark-img" src="/icon.png" alt="智面通" />
        <div class="brand-copy">
          <h1 class="app-title">智面通</h1>
          <p class="brand-subtitle">基于大模型的岗位面试训练系统</p>
        </div>
        <img class="brand-lockup-logo" src="/logo.jpg" alt="" />
      </div>
      <div class="topbar-status" v-if="isLoggedIn">
        <span class="topbar-chip">{{ currentUser?.role === "admin" ? "管理员" : "学习账号" }}</span>
        <span class="topbar-chip soft">{{ currentUser?.uid }}</span>
        <div class="topbar-user-menu" tabindex="0">
          <button class="topbar-avatar-btn" type="button" aria-label="用户菜单">
            <img v-if="currentUser?.avatar_url" class="avatar-image" :src="currentUser.avatar_url" :alt="profileName" />
            <span v-else>{{ profileInitial }}</span>
          </button>
          <div class="topbar-dropdown">
            <p class="topbar-dropdown-name">{{ profileName }}</p>
            <p class="topbar-dropdown-handle">@{{ currentUser?.username }}</p>
            <button class="dropdown-item" type="button" @click="openProfilePanel">设置用户信息</button>
            <button class="dropdown-item danger" type="button" @click="logoutUser">退出登录</button>
          </div>
        </div>
      </div>
      <div class="topbar-status" v-else>
        <span class="topbar-chip">Soft-Neo UI</span>
        <span class="topbar-chip soft">Mimo 驱动</span>
      </div>
    </header>

    <div v-if="!authReady" class="auth-shell">
      <section class="auth-card">
        <p class="eyebrow">Loading</p>
        <h2>正在加载用户信息...</h2>
      </section>
    </div>

    <div v-else-if="!isLoggedIn" class="auth-shell">
      <section class="auth-card auth-card-main">
        <div class="auth-copy">
          <p class="eyebrow">User Access</p>
          <h2>{{ authTitle }}</h2>
          <p class="hero-subtle">先完成登录或注册，再进入你的个人中心。管理员账号也通过这里登录，后续可进入 Django Admin 管理权限。</p>
          <div class="auth-tabs">
            <button class="tab-btn" :class="{ active: authMode === 'login' }" @click="authMode = 'login'">登录</button>
            <button class="tab-btn" :class="{ active: authMode === 'register' }" @click="authMode = 'register'">注册</button>
          </div>
        </div>

        <div class="auth-panel">
          <label v-if="authMode === 'register'" class="field-label">
            名称
            <input v-model="authForm.display_name" class="auth-input" placeholder="用于首页和个人资料展示" />
          </label>
          <label class="field-label">
            用户名
            <input v-model="authForm.username" class="auth-input" placeholder="请输入用户名" />
          </label>
          <label class="field-label">
            密码
            <input v-model="authForm.password" type="password" class="auth-input" placeholder="请输入密码" />
          </label>
          <p v-if="authError" class="auth-error">{{ authError }}</p>
          <button class="primary-btn auth-submit" :disabled="authBusy" @click="submitAuth">
            {{ authBusy ? "提交中..." : authActionText }}
          </button>
          <p class="auth-note">管理员可通过 `python3 manage.py createsuperuser` 创建，并使用 `/admin/` 进入管理后台。</p>
        </div>
      </section>
    </div>

    <div
      v-else
      class="workspace-grid"
      :class="{
        'home-layout': isHomePage,
        'interview-layout': isInterviewPage || isImmersivePage,
        'feedback-layout': isFeedbackPage,
        'growth-layout': isGrowthPage,
        'practice-layout': isPracticePage || isQuestionBankPage,
        'resume-layout': isResumePage,
      }"
    >
      <aside class="nav-rail">
        <span class="nav-section-label">面试规划</span>
        <button
          class="nav-icon"
          :class="{ active: isHomePage }"
          type="button"
          aria-label="个人中心"
          @click="currentPage = 'home'"
        >
          <span>⌂</span>
          <b>个人中心</b>
        </button>
        <button
          class="nav-icon"
          :class="{ active: isInterviewPage }"
          type="button"
          aria-label="面试"
          @click="currentPage = 'interview'"
        >
          <span>✦</span>
          <b>模拟面试</b>
        </button>
        <button
          class="nav-icon"
          :class="{ active: isImmersivePage }"
          type="button"
          aria-label="语音面试"
          @click="enterImmersiveMode"
        >
          <span>◉</span>
          <b>语音面试</b>
        </button>
        <button
          class="nav-icon"
          :class="{ active: isPracticePage }"
          type="button"
          aria-label="专项练习"
          @click="currentPage = 'practice'"
        >
          <span>▣</span>
          <b>专项练习</b>
        </button>
        <button
          class="nav-icon"
          :class="{ active: isResumePage }"
          type="button"
          aria-label="个人简历"
          @click="currentPage = 'resume'"
        >
          <span>▤</span>
          <b>个人简历</b>
        </button>
        <button
          class="nav-icon"
          :class="{ active: isFeedbackPage }"
          type="button"
          aria-label="反馈"
          @click="currentPage = 'feedback'"
        >
          <span>◎</span>
          <b>训练记录</b>
        </button>
        <button
          class="nav-icon"
          :class="{ active: isGrowthPage }"
          type="button"
          aria-label="成长"
          @click="currentPage = 'growth'"
        >
          <span>↗</span>
          <b>成长规划</b>
        </button>
        <span class="nav-section-label">题库学习</span>
        <button
          class="nav-icon"
          :class="{ active: isQuestionBankPage }"
          type="button"
          aria-label="题库刷题"
          @click="currentPage = 'bank'"
        >
          <span>□</span>
          <b>题库刷题</b>
        </button>
        <a v-if="currentUser?.role === 'admin'" class="nav-icon nav-link" href="/admin/" target="_blank" rel="noreferrer">
          <span>A</span>
          <b>管理后台</b>
        </a>
      </aside>

      <main
        class="center-stage"
        :class="{ 'home-mode': isHomePage, 'interview-mode': isInterviewPage, 'immersive-page-mode': isImmersivePage }"
      >
        <section v-if="isHomePage" class="home-shell">
          <aside class="home-sidebar">
            <section class="home-profile-card">
              <div class="home-profile-avatar">
                <img v-if="currentUser?.avatar_url" class="avatar-image" :src="currentUser.avatar_url" :alt="profileName" />
                <span v-else>{{ currentUser?.initials }}</span>
              </div>
              <h2>{{ profileName }}</h2>
              <p class="home-profile-handle">@{{ currentUser?.username }}</p>
              <p class="home-profile-bio">{{ currentUser?.bio || "补充一句你的学习目标，让这个主页更像真正属于你的学习名片。" }}</p>

              <div class="home-profile-meta">
                <p><b>UID</b>{{ currentUser?.uid }}</p>
                <p><b>身份</b>{{ currentUser?.role === "admin" ? "管理员账号" : "个人学习账号" }}</p>
                <p><b>最近学习时长</b>{{ recentLearningTimeText }}</p>
                <p><b>最近动态</b>{{ latestActivityText }}</p>
              </div>
            </section>

          </aside>

          <div class="home-main">
            <section class="home-overview-card">
              <div class="home-overview-header">
                <div>
                  <p class="eyebrow">Overview</p>
                  <h2>学习概览</h2>
                  <p class="hero-subtle">在这里查看你的训练进度、当前重点和最近动态，快速衔接下一轮模拟面试。</p>
                </div>
                <div class="home-overview-actions">
                  <button class="ghost-btn" type="button" @click="currentPage = 'feedback'">查看反馈与总结</button>
                  <button class="ghost-btn" type="button" @click="openProfilePanel">编辑资料</button>
                </div>
              </div>

              <div class="dashboard-stat-grid github-stat-grid">
                <article class="dashboard-stat">
                  <span class="dashboard-stat-label">累计训练</span>
                  <strong>{{ completedSessionsText }}</strong>
                  <p>已完成的模拟面试场次</p>
                </article>
                <article class="dashboard-stat">
                  <span class="dashboard-stat-label">平均分</span>
                  <strong>{{ averageScoreText }}</strong>
                  <p>按已结束训练自动汇总</p>
                </article>
                <article class="dashboard-stat">
                  <span class="dashboard-stat-label">最近方向</span>
                  <strong>{{ latestFocusText }}</strong>
                  <p>当前最值得继续投入的方向</p>
                </article>
              </div>
            </section>

            <section class="home-section-card">
              <div class="home-section-head">
                <div>
                  <p class="eyebrow">Job Target</p>
                  <h3>{{ learningPlanReady ? "我的求职目标" : "你还没有选择岗位目标" }}</h3>
                </div>
                <span class="home-state-badge">{{ learningPlanReady ? "已设置" : "待选择" }}</span>
              </div>

              <div v-if="!learningPlanReady" class="home-target-setup">
                <p class="focus-text">一般求职会围绕 1-2 个岗位准备。先通过引导选择目标岗位，或粘贴招聘需求让 AI 匹配已有题库。</p>
                <div class="home-target-actions">
                  <button class="primary-btn" type="button" @click="openLearningPlanDialog('preset')">
                    选择岗位目标
                  </button>
                  <button class="ghost-btn" type="button" @click="openLearningPlanDialog('custom')">
                    用招聘信息生成
                  </button>
                </div>
              </div>

              <div v-else class="home-target-summary">
                <strong class="focus-value">{{ selectedTargetRoleMeta.label }}</strong>
                <p class="focus-text">{{ jobTrainingPlan?.summary || activeSessionText }}</p>
                <div class="role-direction-panel">
                  <span>要学习的内容</span>
                  <div class="practice-chip-list">
                    <button v-for="topic in roleTrainingDirections" :key="topic" class="practice-chip active" type="button">
                      {{ topic }}
                    </button>
                  </div>
                </div>
                <div class="home-target-actions">
                  <button class="primary-btn" type="button" @click="currentPage = 'interview'">
                    开始模拟面试
                  </button>
                  <button class="ghost-btn" type="button" @click="currentPage = 'practice'">
                    去专项练习
                  </button>
                  <button class="ghost-btn" type="button" @click="editLearningPlanSetup">
                    调整目标
                  </button>
                </div>
              </div>
            </section>

            <section class="home-grid">
              <article class="home-section-card">
                <p class="eyebrow">Recent Performance</p>
                <h3>最近表现与薄弱点</h3>
                <strong class="focus-value">{{ recentScore }}</strong>
                <p class="focus-text">{{ recentWeakness }}</p>
              </article>

              <article class="home-section-card">
                <p class="eyebrow">Next Move</p>
                <h3>下一步建议</h3>
                <ul class="plan-list">
                  <li v-for="item in actionPlan" :key="item">{{ item }}</li>
                </ul>
              </article>
            </section>

            <section class="home-section-card personal-blog-card">
              <div class="home-section-head">
                <div>
                  <p class="eyebrow">Personal Blog</p>
                  <h3>个人博客</h3>
                </div>
                <span class="home-state-badge">{{ homeStudyActivities.length }} 篇</span>
              </div>
              <div class="study-composer blog-composer">
                <div class="study-type-tabs" role="tablist" aria-label="博客类型">
                  <button
                    v-for="type in STUDY_ACTIVITY_TYPES"
                    :key="type.id"
                    class="study-type-btn"
                    :class="{ active: studyActivityForm.activity_type === type.id }"
                    type="button"
                    @click="studyActivityForm.activity_type = type.id"
                  >
                    {{ type.label }}
                  </button>
                </div>
                <input v-model="studyActivityForm.title" class="study-title-input" type="text" maxlength="120" placeholder="标题，比如：今天补了 MySQL 索引" />
                <textarea
                  v-model="studyActivityForm.content"
                  class="study-content-input"
                  rows="4"
                  maxlength="2000"
                  placeholder="写一篇自己的博客。可以是今天的学习打卡，也可以是一次普通分享、复盘或项目记录。"
                ></textarea>
                <div class="study-link-row">
                  <input v-model="studyActivityForm.link_url" class="study-link-input" type="url" placeholder="相关链接，可选。需要以 http:// 或 https:// 开头" />
                  <button class="primary-btn study-publish-btn" type="button" :disabled="studyActivityBusy" @click="publishStudyActivity">
                    {{ studyActivityBusy ? "发布中" : "发布博客" }}
                  </button>
                </div>
                <p v-if="studyActivityError" class="inline-error">{{ studyActivityError }}</p>
              </div>

              <div v-if="homeStudyActivities.length" class="study-feed blog-post-feed">
                <article v-for="item in homeStudyActivities.slice(0, 8)" :key="item.id" class="study-feed-item blog-post-card">
                  <div class="github-feed-body">
                    <div class="study-feed-title-row">
                      <strong>{{ item.title || activityTypeLabel(item.activity_type) }}</strong>
                      <span>{{ activityTypeLabel(item.activity_type) }} · {{ formatActivityTime(item.created_at) }}</span>
                    </div>
                    <p v-if="item.content">{{ item.content }}</p>
                    <a v-if="item.link_url" class="study-blog-link" :href="item.link_url" target="_blank" rel="noreferrer">查看相关链接</a>
                  </div>
                  <button class="icon-mini-btn" type="button" aria-label="删除博客" @click="removeStudyActivity(item.id)">×</button>
                </article>
              </div>
              <div v-else class="home-empty">
                还没有博客。可以先写一篇今天的学习打卡，或者分享一个项目复盘。
              </div>
            </section>
          </div>
        </section>

        <section v-if="isInterviewPage" class="interview-shell">
          <aside class="side-card interview-summary-card">
            <div class="interview-summary-head">
              <div>
                <p class="eyebrow">Job Target</p>
                <h3>目标岗位</h3>
              </div>
            </div>

            <section class="interview-summary-section">
              <div class="interview-current-card">
                <strong>{{ selectedTargetRoleMeta.label }}</strong>
              </div>
              <div class="interview-status-line" :class="{ accent: directionSwitchReady }">
                <span>当前状态</span>
                <strong>{{ interviewStarted ? (directionSwitchReady ? "可进入下一题" : "面试进行中") : "等待开始" }}</strong>
              </div>
            </section>

            <section class="interview-summary-section">
              <p class="summary-label">面试进度</p>
              <div class="interview-question-count-control">
                <span>题目数量</span>
                <div class="question-count-options" role="radiogroup" aria-label="题目数量选择">
                  <button
                    v-for="count in questionCountOptions"
                    :key="count"
                    type="button"
                    :class="{ active: selectedQuestionCount === count }"
                    :disabled="interviewStarted || busy"
                    @click="selectedQuestionCount = count"
                  >
                    {{ count }}
                  </button>
                </div>
              </div>
              <div class="progress-track">
                <div class="progress-fill" :style="{ width: `${progressValue}%` }"></div>
              </div>
              <div class="interview-progress-meta">
                <span>{{ questionProgressText }}</span>
                <span>{{ turnProgressText }}</span>
              </div>
              <div class="question-stepper" :style="{ gridTemplateColumns: `repeat(${questionProgressItems.length}, minmax(0, 1fr))` }" aria-label="面试题单进度">
                <span
                  v-for="item in questionProgressItems"
                  :key="item.number"
                  class="question-step"
                  :class="item.state"
                >
                  {{ item.number }}
                </span>
              </div>
              <div class="interview-mini-stats">
                <div>
                  <span>题数</span>
                  <strong>{{ selectedQuestionCount }}</strong>
                </div>
                <div>
                  <span>已完成</span>
                  <strong>{{ interviewProgress?.completed_questions || 0 }}</strong>
                </div>
                <div>
                  <span>进度</span>
                  <strong>{{ progressValue }}%</strong>
                </div>
              </div>
            </section>
          </aside>

          <section class="chat-panel">
            <header class="panel-header">
              <div>
                <p class="eyebrow">Interview Stream</p>
                <h3>模拟面试对话</h3>
                <p class="panel-subtle">{{ activeRoleLabel }} · {{ questionProgressText }} · {{ turnProgressText }}</p>
              </div>
              <div class="panel-header-actions">
                <button class="primary-btn panel-start-btn" type="button" :disabled="busy" @click="startInterview">
                  {{ interviewStarted ? "重新开始" : "开始面试" }}
                </button>
                <button
                  class="ghost-btn voice-toggle-btn"
                  type="button"
                  :disabled="!ttsSupported"
                  @click="toggleTts"
                >
                  {{ ttsEnabled ? "面试官语音开" : "面试官语音关" }}
                </button>
                <button
                  class="ghost-btn video-toggle-btn"
                  :class="{ active: videoEnabled }"
                  type="button"
                  @click="toggleVideo"
                >
                  {{ videoEnabled ? "面试官视频开" : "面试官视频关" }}
                </button>
              </div>
            </header>

            <div class="message-stage">
              <!-- Interviewer Video Floating Panel -->
              <Teleport to="body">
                <div
                  v-if="videoEnabled && isInterviewPage"
                  class="interviewer-floating-panel"
                  :style="{
                    top: videoPanelTop + 'px',
                    left: videoPanelLeft + 'px',
                  }"
                >
                  <div
                    class="interviewer-floating-panel-drag"
                    @mousedown.prevent="onPanelDragStart"
                    @touchstart.prevent="onPanelDragStart"
                  >
                    <span class="interviewer-floating-panel-title">AI 面试官</span>
                    <button
                      class="interviewer-floating-panel-close"
                      type="button"
                      aria-label="关闭浮窗"
                      @click="toggleVideo"
                    >x</button>
                  </div>
                  <div class="interviewer-floating-panel-body">
                    <video
                      v-if="currentlyPlayingVideoUrl"
                      class="interviewer-floating-panel-video"
                      :src="currentlyPlayingVideoUrl"
                      autoplay
                      playsinline
                      @ended="onPopupVideoEnded"
                    ></video>
                    <img
                      v-else
                      class="interviewer-floating-panel-image"
                      :src="interviewerPortrait"
                      alt="面试官"
                    />
                    <div
                      v-if="videoGenerationStatus === 'processing'"
                      class="video-loading-overlay"
                    >
                      <div class="video-loading-dots">
                        <span></span><span></span><span></span>
                      </div>
                    </div>
                  </div>
                </div>
              </Teleport>

              <div ref="messageListRef" class="message-list" @scroll="updateMessageScrollMetrics">
                <div v-if="messages.length === 0" class="empty-state chat-empty-state">
                  <p class="empty-copy">对话会在这里显示。点击上方或左侧的“开始面试”进入第一题。</p>
                </div>

                <article
                  v-for="(message, index) in messages"
                  :key="index"
                  class="message-row"
                  :class="message.role"
                >
                  <div class="message-avatar" :class="message.role">
                    <img
                      v-if="message.role === 'user' && currentUser?.avatar_url"
                      class="avatar-image"
                      :src="currentUser.avatar_url"
                      :alt="profileName"
                    />
                    <template v-else>
                      {{ message.role === "assistant" ? "AI" : profileInitial }}
                    </template>
                  </div>
                  <div class="message-bubble" :class="message.role">
                    <p class="message-role">
                      {{ message.role === "assistant" ? "AI 面试官" : "你" }}
                      <span v-if="message.keyword">· {{ message.keyword }}</span>
                    </p>
                    <p class="message-content">{{ message.content }}</p>
                  </div>
                </article>
                <article
                  v-if="showInterviewerThinking"
                  class="message-row assistant thinking-row"
                  aria-live="polite"
                  aria-label="面试官思考中"
                >
                  <div class="message-avatar assistant">AI</div>
                  <div class="message-bubble assistant thinking-bubble">
                    <p class="message-role">AI 面试官</p>
                    <div class="thinking-indicator">
                      <span class="thinking-copy">{{ interviewerThinkingText }}</span>
                      <span class="thinking-dots" aria-hidden="true">
                        <i></i>
                        <i></i>
                        <i></i>
                      </span>
                    </div>
                  </div>
                </article>
              </div>

              <div
                ref="messageScrollbarRef"
                class="message-slider-wrap"
                :class="{ idle: !showMessageSlider }"
                @click="handleScrollbarTrackClick"
              >
                <div
                  class="message-slider-thumb"
                  :style="{ height: `${messageThumbHeight}px`, transform: `translateY(${messageThumbOffset}px)` }"
                  @click.stop
                  @mousedown="handleScrollbarThumbMouseDown"
                ></div>
              </div>
            </div>

            <footer class="composer">
              <textarea
                v-model="inputText"
                class="composer-input"
                rows="1"
                :disabled="!interviewStarted || busy || voiceBusy"
                placeholder="输入你的回答，系统会先给即时反馈，再按当前题继续追问或推进下一题..."
                @keydown.enter.exact.prevent="sendMessage"
              />
              <div v-if="isRecording || voiceTranscriptDraft" class="live-transcript-card" :class="{ empty: !voiceTranscriptDraft.trim() }">
                <span>实时识别</span>
                <p>
                  {{ voiceTranscriptDraft || (browserSpeechSupported ? "正在聆听，请自然作答..." : "正在录音，结束后会识别成文字。") }}
                </p>
              </div>
              <div class="composer-actions">
                <div class="composer-buttons">
                  <button
                    class="ghost-btn voice-record-btn"
                    :class="{ recording: isRecording }"
                    :disabled="busy || voiceBusy || !interviewStarted || !voiceSupported"
                    @click="isRecording ? stopVoiceRecording() : startVoiceRecording()"
                  >
                    {{
                      !voiceSupported
                        ? "当前浏览器不支持录音"
                        : isRecording
                          ? "结束录音"
                          : voiceBusy
                            ? "识别中..."
                            : "语音回答"
                    }}
                  </button>
                  <button class="ghost-btn" :disabled="busy || !sessionId" @click="endInterview">
                    结束面试
                  </button>
                  <button class="primary-btn send-btn" :disabled="!canSend" @click="sendMessage">
                    {{ busy ? "处理中..." : "发送回答" }}
                  </button>
                </div>
                <p class="voice-hint">
                  {{ isRecording ? "正在收音，请自然作答。再次点击即可停止并提交。" : "支持文字与语音作答，新的 AI 提问会自动语音播报。" }}
                </p>
              </div>
            </footer>
          </section>
        </section>

        <section
          v-if="isImmersivePage"
          class="immersive-mode"
          :class="{
            recording: isRecording,
            thinking: busy || voiceBusy,
            idle: !voicePracticeStarted,
          }"
        >
          <header class="immersive-topbar">
            <div class="immersive-title">
              <span class="immersive-status-dot"></span>
              <strong>语音模拟面试</strong>
            </div>
            <button class="immersive-exit-btn" type="button" aria-label="退出语音面试" @click="exitImmersiveMode">
              退出
            </button>
          </header>

          <main class="immersive-layout">
            <section class="immersive-visual-panel">
              <div class="immersive-stage">
                <p class="immersive-role">{{ voicePracticeRoleText }}</p>
                <p class="immersive-topic">{{ voicePracticeTopicText }}</p>

                <button
                  class="immersive-orb"
                  type="button"
                  :disabled="voiceBusy"
                  :aria-label="immersiveActionText"
                  @click="handleImmersivePrimaryAction"
                >
                  <span class="immersive-orb-core"></span>
                  <span class="immersive-orb-ring"></span>
                </button>

                <p class="immersive-action-text">{{ immersiveActionText }}</p>
                <p class="immersive-state-text">{{ immersiveModeLabel }}</p>
                <div class="immersive-voiceprint" :class="{ active: isRecording }" aria-hidden="true">
                  <span></span><span></span><span></span><span></span><span></span>
                  <span></span><span></span><span></span><span></span>
                </div>
              </div>

              <footer class="immersive-controls">
                <button
                  class="immersive-round-btn"
                  type="button"
                  :disabled="!voicePracticeStarted"
                  aria-label="打断面试官"
                  @click="interruptAssistant"
                >
                  <span class="pause-icon"></span>
                </button>
                <div class="immersive-dots" aria-hidden="true">
                  <span></span><span></span><span></span><span></span><span></span>
                </div>
                <button
                  class="immersive-round-btn end"
                  type="button"
                  :disabled="busy || !voicePracticeStarted"
                  aria-label="结束语音面试"
                  @click="endVoicePracticeSession"
                >
                  <span class="close-icon"></span>
                </button>
              </footer>
            </section>

            <aside class="immersive-transcript-panel">
              <div class="immersive-context-card">
                <p class="eyebrow">Voice Interview</p>
                <h3>{{ voicePracticeStarted ? latestAssistantMessage : "等待开始完整语音面试" }}</h3>
                <div class="immersive-progress-line">
                  <span>{{ voicePracticeProgressText }}</span>
                  <b>{{ voicePracticeScoreText }}</b>
                </div>
              </div>

              <section class="immersive-analysis-card">
                <div class="immersive-record-head">
                  <div>
                    <p class="eyebrow">Speech Metrics</p>
                    <h3>口语表现</h3>
                  </div>
                  <span>{{ voiceAnalysisDuration ? `${voiceAnalysisDuration}s` : "待采集" }}</span>
                </div>
                <div class="voice-metric-grid">
                  <article v-for="item in voiceAnalysisCards" :key="item.label">
                    <span>{{ item.label }}</span>
                    <strong>{{ item.value }}</strong>
                    <p>{{ item.note }}</p>
                  </article>
                </div>
              </section>
            </aside>

            <aside class="immersive-notes-panel">
              <div class="voice-detail-grid">
                <section class="immersive-record-card">
                  <div class="immersive-record-head">
                    <div>
                      <p class="eyebrow">Transcript</p>
                      <h3>文字记录</h3>
                    </div>
                    <span>{{ voicePracticeMessages.length }} 条</span>
                  </div>
                  <div class="immersive-record-list">
                    <article
                      v-for="(message, index) in voicePracticeMessages.slice(-6)"
                      :key="`immersive-${index}-${message.role}`"
                      class="immersive-record-item"
                      :class="message.role"
                    >
                      <span>{{ message.role === "assistant" ? "AI 面试官" : "你" }}</span>
                      <p>{{ message.content }}</p>
                    </article>
                    <article v-if="isRecording || voiceTranscriptDraft" class="immersive-record-item live">
                      <span>实时识别</span>
                      <p>
                        {{ voiceTranscriptDraft || (browserSpeechSupported ? "正在聆听，请自然作答..." : "正在录音，结束后会识别成文字。") }}
                      </p>
                    </article>
                    <p v-if="voicePracticeMessages.length === 0 && !isRecording && !voiceTranscriptDraft" class="immersive-empty-record">开始后会在这里同步显示语音面试记录，结束后生成模拟面试报告。</p>
                  </div>
                </section>

                <section class="immersive-text-card voice-coach-card">
                  <p class="eyebrow">Coaching</p>
                  <h3>口语改进建议</h3>
                  <ul>
                    <li v-for="tip in voiceCoachingTips" :key="tip">{{ tip }}</li>
                  </ul>
                </section>
              </div>
            </aside>
          </main>
        </section>

        <section v-if="isQuestionBankPage" class="page-card question-bank-page">
          <header class="panel-header page-header">
            <div>
              <p class="eyebrow">Question Bank</p>
              <h3>题库刷题</h3>
              <p class="panel-subtle">围绕当前岗位目标和学习方向刷题，评分会保存为你的刷题记录。</p>
            </div>
            <div class="panel-header-actions">
              <button class="ghost-btn" type="button" :disabled="questionBankBusy" @click="loadQuestionBank">
                {{ questionBankBusy ? "加载中..." : "刷新题库" }}
              </button>
              <button class="ghost-btn" type="button" @click="editLearningPlanSetup">
                调整岗位目标
              </button>
            </div>
          </header>

          <section class="question-bank-hero">
            <div class="question-bank-title">
              <p class="eyebrow">Current Target</p>
              <h3>{{ questionBankRoleLabel || selectedTargetRoleMeta.label }}</h3>
              <p>{{ questionBankTopics.length ? `已按 ${questionBankTopics.length} 个方向筛选题库。` : "将按当前岗位目标加载题库。" }}</p>
              <div class="practice-chip-list">
                <button v-for="topic in roleTrainingDirections" :key="topic" class="practice-chip active" type="button">
                  {{ topic }}
                </button>
              </div>
            </div>
            <div class="question-bank-progress-card">
              <span>刷题进度</span>
              <strong>{{ questionBankProgressSummary.attempted }} / {{ questionBankProgressSummary.total }}</strong>
              <div class="dimension-bar">
                <span :style="{ width: `${questionBankProgressSummary.attemptedRate}%` }"></span>
              </div>
              <p>已评分 {{ questionBankProgressSummary.evaluated }} 题 · 平均分 {{ questionBankProgressSummary.averageText }}</p>
            </div>
          </section>

          <p v-if="questionBankError" class="auth-error practice-page-error">{{ questionBankError }}</p>
          <div v-if="questionBankBusy && !questionBankQuestions.length" class="empty-state page-empty">
            正在加载当前方向的题库...
          </div>
          <div v-else-if="!questionBankQuestions.length" class="empty-state page-empty">
            当前岗位方向暂时没有可刷题目。可以先调整岗位目标或补充题库数据。
          </div>

          <section v-else class="question-bank-list">
            <article v-for="(question, index) in questionBankQuestions" :key="question.id" class="practice-question-card question-bank-card">
              <div class="practice-question-head">
                <div>
                  <span>第 {{ index + 1 }} 题 · {{ question.topic }}</span>
                  <h3>{{ question.category_label || question.category || "题库练习" }}</h3>
                </div>
                <b>{{ questionBankRecords[question.id]?.score_total != null ? `${Math.round(questionBankRecords[question.id].score_total)} 分` : question.level || "medium" }}</b>
              </div>
              <p class="practice-question-text">{{ question.question }}</p>
              <textarea
                v-model="questionBankAnswers[question.id]"
                class="practice-answer-input"
                rows="4"
                placeholder="写下你的答案，系统评分后会保存这道题的刷题记录..."
              />
              <div v-if="questionBankRevealed[question.id]" class="practice-reference">
                <div v-if="question.reference_points?.length">
                  <span>参考要点</span>
                  <ul>
                    <li v-for="point in question.reference_points" :key="point">{{ point }}</li>
                  </ul>
                </div>
                <div v-if="question.follow_up_angles?.length">
                  <span>追问方向</span>
                  <ul>
                    <li v-for="angle in question.follow_up_angles" :key="angle">{{ angle }}</li>
                  </ul>
                </div>
                <p v-if="question.knowledge_excerpt">{{ question.knowledge_excerpt }}</p>
              </div>
              <div class="practice-card-actions">
                <button class="primary-btn" type="button" :disabled="questionBankEvaluationBusy[question.id]" @click="evaluateQuestionBankAnswer(question)">
                  {{ questionBankEvaluationBusy[question.id] ? "评分中..." : "评分并保存" }}
                </button>
                <button class="ghost-btn" type="button" @click="toggleQuestionBankReference(question.id)">
                  {{ questionBankRevealed[question.id] ? "收起参考" : "查看参考要点" }}
                </button>
              </div>
              <div
                v-if="questionBankRecords[question.id]?.evaluation"
                class="practice-evaluation"
                :class="practiceEvaluationTone(questionBankRecords[question.id].evaluation)"
              >
                <div class="practice-evaluation-score">
                  <strong>{{ Math.round(questionBankRecords[question.id].score_total ?? questionBankRecords[question.id].evaluation?.score_total ?? 0) }}</strong>
                  <span>/ 100</span>
                </div>
                <div>
                  <b>{{ questionBankRecords[question.id].evaluation?.summary || "已保存刷题记录" }}</b>
                  <p v-if="questionBankRecords[question.id].evaluation?.weakness">短板：{{ questionBankRecords[question.id].evaluation.weakness }}</p>
                  <p v-if="questionBankRecords[question.id].evaluation?.suggestion">建议：{{ questionBankRecords[question.id].evaluation.suggestion }}</p>
                  <small>最近保存：{{ formatActivityTime(questionBankRecords[question.id].updated_at) }}</small>
                </div>
              </div>
            </article>
          </section>
        </section>

        <section v-if="isPracticePage" class="page-card practice-page">
          <header class="panel-header page-header">
            <div>
              <p class="eyebrow">Target Practice</p>
              <h3>专项练习</h3>
              <p class="panel-subtle">先选择专项来源：按知识方向生成，或从最近一场训练记录生成。</p>
            </div>
            <div class="panel-header-actions">
              <button v-if="practiceQuestions.length" class="ghost-btn" type="button" @click="resetPracticeBoard">
                重新选择来源
              </button>
              <button class="ghost-btn" type="button" @click="currentPage = 'growth'">
                返回成长规划
              </button>
            </div>
          </header>

          <div v-if="!practiceQuestions.length" class="practice-entry-grid">
            <section class="practice-entry-card">
              <div class="practice-entry-head">
                <p class="eyebrow">By Topic</p>
                <h3>根据方向生成专项训练</h3>
                <p>适合你已经知道要练哪个知识点时使用。</p>
              </div>

              <div class="practice-entry-form">
                <label class="field-label">
                  目标岗位
                  <select v-model="selectedTargetRole" class="auth-input role-select" :disabled="practiceBusy" @change="syncTargetRoleToBackendRole">
                    <option v-for="role in CORE_TARGET_ROLES" :key="role.id" :value="role.id">{{ role.label }}</option>
                  </select>
                </label>

                <label class="field-label">
                  练习方向
                  <input
                    v-model="practiceDirection"
                    class="auth-input"
                    list="practice-topic-options"
                    placeholder="例如：MVCC、线程同步、Transformer、数组扩容"
                    :disabled="practiceBusy"
                  />
                  <datalist id="practice-topic-options">
                    <option v-for="topic in selectedRoleTopics" :key="topic" :value="topic" />
                  </datalist>
                </label>

                <label class="field-label">
                  题目数量
                  <select v-model.number="practiceQuestionCount" class="auth-input role-select" :disabled="practiceBusy">
                    <option v-for="count in questionCountOptions" :key="count" :value="count">
                      {{ count }} 题
                    </option>
                  </select>
                </label>
              </div>

              <div class="practice-chip-box">
                <span>推荐方向</span>
                <div class="practice-chip-list">
                  <button
                    v-for="item in practiceDirectionOptions"
                    :key="item"
                    class="practice-chip"
                    type="button"
                    :class="{ active: practiceDirection === item }"
                    @click="selectPracticeDirection(item)"
                  >
                    {{ item }}
                  </button>
                </div>
              </div>

              <button class="primary-btn" type="button" :disabled="practiceBusy" @click="generateTargetedPractice">
                {{ practiceBusy ? "生成中..." : "按方向生成" }}
              </button>
            </section>

            <section class="practice-entry-card">
              <div class="practice-entry-head">
                <p class="eyebrow">From History</p>
                <h3>根据最近训练记录生成</h3>
                <p>选择一场已完成的模拟面试，系统会按那一场的薄弱点生成题卡。</p>
              </div>

              <div v-if="practiceRecentRecords.length" class="practice-history-list">
                <article v-for="record in practiceRecentRecords" :key="record.session_id" class="practice-history-item">
                  <div class="practice-history-score">
                    <strong>{{ record.total_score ?? "--" }}</strong>
                    <span>分</span>
                  </div>
                  <div>
                    <b>{{ record.role_label || "模拟面试" }}</b>
                    <p>{{ record.headline || record.current_keyword || "暂无摘要" }}</p>
                    <small>{{ formatHistoryDate(record.ended_at || record.updated_at) }} · {{ record.tasks_completed || 0 }} 题</small>
                  </div>
                  <button class="ghost-btn" type="button" :disabled="practiceBusy" @click="generatePracticeFromHistoryRecord(record)">
                    生成
                  </button>
                </article>
              </div>
              <div v-else class="practice-history-empty">
                <h3>暂无可用记录</h3>
                <p>完成并结束一场模拟面试后，这里会出现最近训练记录。</p>
              </div>
            </section>
          </div>

          <p v-if="practiceError" class="auth-error practice-page-error">{{ practiceError }}</p>

          <div v-if="practiceQuestions.length" class="practice-session-layout">
            <section class="practice-board">
              <div v-if="practiceSourceSession || practiceTrainingPlan.length" class="practice-source-panel">
                <div>
                  <p class="eyebrow">From Interview</p>
                  <h3>
                    {{ practiceSourceSession?.weakest_topic || practiceDirection || "本次复盘专项" }}
                  </h3>
                  <p>
                    {{
                      practiceSourceSession?.headline ||
                      "已根据本次模拟面试记录提取薄弱方向，下面题卡可直接用于专项训练。"
                    }}
                  </p>
                </div>
                <ol v-if="practiceTrainingPlan.length">
                  <li v-for="item in practiceTrainingPlan" :key="item">{{ item }}</li>
                </ol>
              </div>

              <section class="practice-score-panel" :class="practiceScoreSummary.tone">
                <div class="practice-score-main">
                  <p class="eyebrow">Practice Score</p>
                  <div class="practice-score-number">
                    <strong>{{ practiceScoreSummary.scoreText }}</strong>
                    <span>/ 100</span>
                  </div>
                  <b>{{ practiceScoreSummary.grade }}</b>
                </div>
                <div class="practice-score-stats">
                  <article>
                    <span>已评分</span>
                    <strong>{{ practiceScoreSummary.evaluated }} / {{ practiceScoreSummary.total }}</strong>
                    <p>{{ practiceScoreSummary.evaluationRate }}%</p>
                  </article>
                  <article>
                    <span>作答完成</span>
                    <strong>{{ practiceScoreSummary.answered }} / {{ practiceScoreSummary.total }}</strong>
                    <p>{{ practiceScoreSummary.completionRate }}%</p>
                  </article>
                  <article>
                    <span>最低维度</span>
                    <strong>{{ practiceScoreSummary.weakestDimension?.label || "待生成" }}</strong>
                    <p>{{ practiceScoreSummary.weakestDimension ? `${practiceScoreSummary.weakestDimension.percent}%` : "先评价答案" }}</p>
                  </article>
                </div>
                <div class="practice-score-action">
                  <span>下一步</span>
                  <p>{{ practiceScoreSummary.nextAction }}</p>
                </div>
              </section>

              <article v-for="(question, index) in practiceQuestions" :key="question.id" class="practice-question-card">
                <div class="practice-question-head">
                  <div>
                    <span>第 {{ index + 1 }} 题</span>
                    <h3>{{ question.topic }}</h3>
                  </div>
                  <b>{{ question.level || "medium" }}</b>
                </div>
                <p class="practice-question-text">{{ question.question }}</p>
                <textarea
                  v-model="practiceAnswers[question.id]"
                  class="practice-answer-input"
                  rows="4"
                  placeholder="先写下自己的答案，再展开参考要点对照..."
                />
                <div v-if="practiceRevealed[question.id]" class="practice-reference">
                  <div v-if="question.reference_points?.length">
                    <span>参考要点</span>
                    <ul>
                      <li v-for="point in question.reference_points" :key="point">{{ point }}</li>
                    </ul>
                  </div>
                  <div v-if="question.follow_up_angles?.length">
                    <span>追问方向</span>
                    <ul>
                      <li v-for="angle in question.follow_up_angles" :key="angle">{{ angle }}</li>
                    </ul>
                  </div>
                  <p v-if="question.knowledge_excerpt">{{ question.knowledge_excerpt }}</p>
                </div>
                <div class="practice-card-actions">
                  <button class="primary-btn" type="button" :disabled="practiceEvaluationBusy[question.id]" @click="evaluatePracticeAnswer(question)">
                    {{ practiceEvaluationBusy[question.id] ? "评价中..." : "评价答案" }}
                  </button>
                  <button class="ghost-btn" type="button" @click="togglePracticeReference(question.id)">
                    {{ practiceRevealed[question.id] ? "收起参考" : "查看参考要点" }}
                  </button>
                </div>
                <div
                  v-if="practiceEvaluations[question.id]"
                  class="practice-evaluation"
                  :class="practiceEvaluationTone(practiceEvaluations[question.id])"
                >
                  <div class="practice-evaluation-score">
                    <strong>{{ Math.round(practiceEvaluations[question.id].score_total ?? 0) }}</strong>
                    <span>/ 100</span>
                  </div>
                  <div>
                    <b>{{ practiceEvaluations[question.id].summary || "已完成评价" }}</b>
                    <p v-if="practiceEvaluations[question.id].weakness">短板：{{ practiceEvaluations[question.id].weakness }}</p>
                    <p v-if="practiceEvaluations[question.id].suggestion">建议：{{ practiceEvaluations[question.id].suggestion }}</p>
                  </div>
                </div>
              </article>
            </section>
          </div>
        </section>

        <section v-if="isFeedbackPage" class="page-card feedback-page">
          <header class="panel-header page-header">
            <div>
              <p class="eyebrow">{{ isFeedbackDetailMode ? "Training Review" : "Training Archive" }}</p>
              <h3>{{ isFeedbackDetailMode ? "训练情况" : "历史训练记录" }}</h3>
              <p class="panel-subtle">
                {{ isFeedbackDetailMode ? "查看这次模拟面试的表现、短板与下一步练习建议。" : "选择一条已完成的训练记录，进入对应复盘详情。" }}
              </p>
            </div>
            <div class="panel-header-actions">
              <button
                v-if="isFeedbackDetailMode"
                class="primary-btn panel-start-btn"
                type="button"
                :disabled="practiceBusy"
                @click="generatePracticeFromFeedback"
              >
                {{ practiceBusy ? "生成中..." : "生成本次专项题" }}
              </button>
              <button v-if="isFeedbackDetailMode" class="ghost-btn" type="button" @click="returnToHistoryList">
                返回历史记录
              </button>
              <button v-else class="ghost-btn" type="button" :disabled="historyBusy" @click="loadTrainingHistory({ selectFirst: false })">
                刷新记录
              </button>
            </div>
          </header>

          <div v-if="isFeedbackDetailMode" class="feedback-workspace">
            <section class="feedback-hero">
              <div class="feedback-score-card">
                <div class="feedback-score-row">
                  <strong>{{ feedbackScoreText }}</strong>
                  <span>/ 100</span>
                </div>
                <span class="feedback-grade" :class="feedbackGrade.tone">{{ feedbackGrade.label }}</span>
              </div>
              <div class="feedback-hero-main">
                <div class="feedback-hero-titleline">
                  <p class="eyebrow">Key Takeaway</p>
                  <h3>{{ feedbackSummaryLine }}</h3>
                </div>
                <div class="feedback-stat-grid">
                  <div v-for="item in feedbackQuickStats" :key="item.label" class="feedback-stat">
                    <span>{{ item.label }}</span>
                    <strong>{{ item.value }}</strong>
                  </div>
                </div>
              </div>
            </section>

            <section class="feedback-signal-strip">
              <article v-for="item in feedbackSignalCards" :key="item.label" class="signal-card" :class="item.tone">
                <span>{{ item.label }}</span>
                <strong>{{ item.value }}</strong>
              </article>
            </section>

            <section class="feedback-report-entry feedback-panel" role="button" tabindex="0" @click="openDetailedReport" @keydown.enter.prevent="openDetailedReport">
              <div>
                <p class="eyebrow">Detailed Report</p>
                <h3>查看详细报告</h3>
                <p class="feedback-muted">
                  展开多维度分析、逐题评分、每轮回答记录和改进建议；可导出为 PDF 留档。
                </p>
              </div>
              <div class="report-entry-stats">
                <span>{{ detailedReportMeta.taskCount }} 题</span>
                <strong>{{ detailedReportMeta.scoreText }}</strong>
                <button class="ghost-btn" type="button" @click.stop="openDetailedReport">打开报告</button>
              </div>
            </section>

            <section class="feedback-content-grid">
              <div class="feedback-column">
                <article class="feedback-panel feedback-ability-panel">
                  <div class="feedback-panel-head">
                    <div>
                      <p class="eyebrow">Interview Signals</p>
                      <h3>面试信号</h3>
                    </div>
                    <span v-if="weakestFeedbackDimension" class="feedback-pill risk">
                      {{ feedbackPriorityLabel }}
                    </span>
                  </div>
                  <div v-if="feedbackDimensionRows.length" class="dimension-list">
                    <div
                      v-for="dimension in feedbackDimensionRows"
                      :key="dimension.key"
                      class="dimension-row"
                      :class="dimension.tone"
                    >
                      <div class="dimension-row-top">
                        <span>{{ dimension.label }}</span>
                        <strong>{{ dimension.value }} / {{ dimension.max }}</strong>
                      </div>
                      <div class="dimension-bar">
                        <span :style="{ width: `${dimension.percent}%` }"></span>
                      </div>
                      <div class="dimension-row-bottom">
                        <em>{{ Math.round(dimension.percent) }}%</em>
                        <b>{{ dimension.statusLabel }}</b>
                      </div>
                      <p v-if="dimension.evidence" class="signal-note">{{ dimension.evidence }}</p>
                      <p v-if="dimension.improvement" class="signal-note improve">改进：{{ dimension.improvement }}</p>
                    </div>
                  </div>
                  <p v-else class="feedback-muted">本轮还没有形成可展示的维度评分。</p>
                </article>

                <article class="feedback-panel">
                  <div class="feedback-panel-head">
                    <div>
                      <p class="eyebrow">Action Plan</p>
                      <h3>下一步行动</h3>
                    </div>
                  </div>
                  <ol class="action-checklist">
                    <li v-for="item in feedbackActionItems" :key="item">{{ item }}</li>
                  </ol>
                  <div v-if="feedbackAnswerRewrite" class="answer-rewrite-card">
                    <span>下次可以这样组织</span>
                    <p>{{ feedbackAnswerRewrite }}</p>
                  </div>
                </article>
              </div>

              <div class="feedback-column">
                <article class="feedback-panel feedback-diagnosis-panel">
                  <div class="feedback-panel-head">
                    <div>
                      <p class="eyebrow">Diagnosis</p>
                      <h3>问题诊断</h3>
                    </div>
                  </div>
                  <div v-if="feedbackDiagnosisItems.length" class="issue-list">
                    <div v-for="(item, index) in feedbackDiagnosisItems" :key="`${item.issue}-${index}`" class="issue-card">
                      <span>{{ index + 1 }}</span>
                      <div>
                        <strong>{{ item.issue }}</strong>
                        <p v-if="item.evidence"><b>证据：</b>{{ item.evidence }}</p>
                        <p v-if="item.impact"><b>影响：</b>{{ item.impact }}</p>
                        <p v-if="item.action"><b>练法：</b>{{ item.action }}</p>
                      </div>
                    </div>
                  </div>
                  <p v-else class="feedback-muted">暂无明确短板，建议继续完成下一轮训练观察趋势。</p>
                </article>

                <article class="feedback-panel">
                  <div class="feedback-panel-head">
                    <div>
                      <p class="eyebrow">Strengths</p>
                      <h3>可以保留的优势</h3>
                    </div>
                  </div>
                  <div v-if="feedbackStrengthItems.length" class="strength-list">
                    <p v-for="item in feedbackStrengthItems" :key="item">{{ item }}</p>
                  </div>
                  <p v-else class="feedback-muted">完成整场总结后，这里会提炼可以继续保持的表达方式。</p>
                </article>
              </div>
            </section>

            <details class="feedback-detail">
              <summary>查看完整原始评估</summary>
              <div class="feedback-detail-grid">
                <article v-if="currentReport">
                  <h4>最近话题反馈</h4>
                  <p><b>薄弱点：</b>{{ currentReport.weakness || "暂无" }}</p>
                  <p><b>建议：</b>{{ currentReport.suggestion || "暂无" }}</p>
                </article>
                <article v-if="finalReport">
                  <h4>整场总结</h4>
                  <p><b>核心优势：</b>{{ finalReport.strengths || "暂无" }}</p>
                  <p><b>系统性弱点：</b>{{ finalReport.weaknesses || "暂无" }}</p>
                  <p><b>学习路径：</b>{{ finalReport.path || "暂无" }}</p>
                </article>
              </div>
            </details>
          </div>

          <section v-else class="feedback-history-section">
            <div v-if="historyError" class="empty-state page-empty">{{ historyError }}</div>
            <div v-else-if="!trainingHistory.length && !historyBusy" class="empty-state page-empty">
              暂时还没有历史训练记录。完成并结束一场面试后，记录会自动保存在这里。
            </div>
            <div v-else class="history-list-panel history-list-full">
              <div class="history-list-toolbar">
                <span>{{ trainingHistory.length }} 条记录</span>
                <small v-if="historyBusy">正在刷新...</small>
              </div>
              <div class="history-record-grid">
                <button
                  v-for="record in trainingHistory"
                  :key="record.session_id"
                  class="history-item"
                  :class="{ active: selectedHistoryRecord?.session_id === record.session_id }"
                  type="button"
                  @click="openHistoryRecord(record.session_id)"
                >
                  <span class="history-score">{{ record.total_score ?? "--" }}</span>
                  <span class="history-main">
                    <strong>{{ record.role_label || "模拟面试" }}</strong>
                    <small>{{ formatHistoryDate(record.ended_at || record.updated_at) }} · {{ record.tasks_completed || 0 }} 题</small>
                    <em>{{ record.headline || record.current_keyword || "暂无摘要" }}</em>
                  </span>
                </button>
              </div>
            </div>
          </section>
        </section>

        <div v-if="showDetailedReport" class="report-dialog-backdrop" @click.self="closeDetailedReport">
          <section id="detailed-report-print" class="report-dialog-card">
            <header class="report-dialog-head">
              <div>
                <p class="eyebrow">Interview Report</p>
                <h3>模拟面试详细报告</h3>
                <p>{{ detailedReportMeta.roleLabel }} · {{ detailedReportMeta.time }} · 共 {{ detailedReportMeta.taskCount }} 题</p>
              </div>
              <div class="report-dialog-actions">
                <button class="ghost-btn" type="button" @click="exportDetailedReportPdf">导出 PDF</button>
                <button class="ghost-btn report-dialog-close" type="button" @click="closeDetailedReport">关闭</button>
              </div>
            </header>

            <section class="report-summary-band">
              <article>
                <span>综合评分</span>
                <strong>{{ detailedReportMeta.scoreText }}</strong>
              </article>
              <article>
                <span>完成题数</span>
                <strong>{{ detailedReportMeta.taskCount }}</strong>
              </article>
              <article>
                <span>主要风险</span>
                <strong>{{ weakestFeedbackDimension?.label || "待生成" }}</strong>
              </article>
              <article>
                <span>优势信号</span>
                <strong>{{ strongestFeedbackDimension?.label || "待生成" }}</strong>
              </article>
            </section>

            <section class="report-section">
              <div class="report-section-head">
                <h4>整体结论</h4>
                <p>{{ detailedReportMeta.headline }}</p>
              </div>
              <div class="report-two-column">
                <article>
                  <h5>核心优势</h5>
                  <ul>
                    <li v-for="item in feedbackStrengthItems" :key="item">{{ item }}</li>
                    <li v-if="!feedbackStrengthItems.length">暂无明确优势总结。</li>
                  </ul>
                </article>
                <article>
                  <h5>下一步行动</h5>
                  <ol>
                    <li v-for="item in feedbackActionItems" :key="item">{{ item }}</li>
                  </ol>
                </article>
              </div>
            </section>

            <section class="report-section">
              <div class="report-section-head">
                <h4>多维度分析</h4>
                <p>按本轮所有题目的面试信号聚合，分数越低越需要优先复盘。</p>
              </div>
              <div class="report-dimension-grid">
                <article v-for="dimension in detailedReportDimensionRows" :key="dimension.label" class="report-dimension-card" :class="dimension.tone">
                  <div>
                    <strong>{{ dimension.label }}</strong>
                    <span>{{ dimension.percent }}%</span>
                  </div>
                  <div class="dimension-bar">
                    <span :style="{ width: `${dimension.percent}%` }"></span>
                  </div>
                  <p v-if="dimension.evidence">{{ dimension.evidence }}</p>
                  <p v-if="dimension.improvement">改进：{{ dimension.improvement }}</p>
                </article>
              </div>
            </section>

            <section class="report-section">
              <div class="report-section-head">
                <h4>逐题与逐回答复盘</h4>
                <p>每道题保留题目、用户回答、AI 追问/反馈和本题评分，方便回看表达过程。</p>
              </div>
              <div v-if="detailedReportTasks.length" class="report-task-list">
                <article v-for="task in detailedReportTasks" :key="task.id" class="report-task-card">
                  <div class="report-task-head">
                    <div>
                      <span>第 {{ task.index }} 题 · {{ task.keyword || "综合题" }}</span>
                      <h5>{{ task.question || "题目内容未记录" }}</h5>
                    </div>
                    <strong :class="task.tone">{{ task.scoreText }}</strong>
                  </div>

                  <div class="report-task-summary">
                    <p v-if="task.summary"><b>本题结论：</b>{{ task.summary }}</p>
                    <p v-if="task.strength"><b>亮点：</b>{{ task.strength }}</p>
                    <p v-if="task.weakness"><b>短板：</b>{{ task.weakness }}</p>
                    <p v-if="task.suggestion"><b>建议：</b>{{ task.suggestion }}</p>
                  </div>

                  <div v-if="task.dimensions.length" class="report-mini-dimensions">
                    <span v-for="dimension in task.dimensions" :key="dimension.key">
                      {{ dimension.label }} {{ dimension.score }}
                    </span>
                  </div>

                  <div v-if="task.messages.length" class="report-conversation">
                    <div v-for="(message, messageIndex) in task.messages" :key="messageIndex" :class="message.role">
                      <span>{{ message.role === "assistant" ? "AI 面试官" : "你的回答" }}</span>
                      <p>{{ message.content }}</p>
                    </div>
                  </div>

                  <div v-if="task.diagnosis.length || task.actionItems.length || task.answerRewrite" class="report-task-followup">
                    <div v-if="task.diagnosis.length">
                      <h6>问题诊断</h6>
                      <p v-for="item in task.diagnosis" :key="item.issue">
                        {{ item.issue }}<template v-if="item.action"> · {{ item.action }}</template>
                      </p>
                    </div>
                    <div v-if="task.actionItems.length">
                      <h6>练习动作</h6>
                      <p v-for="item in task.actionItems" :key="item">{{ item }}</p>
                    </div>
                    <div v-if="task.answerRewrite">
                      <h6>参考组织方式</h6>
                      <p>{{ task.answerRewrite }}</p>
                    </div>
                  </div>
                </article>
              </div>
              <p v-else class="feedback-muted">这场训练暂时没有逐题记录。完成并结束模拟面试后会自动生成。</p>
            </section>
          </section>
        </div>

        <section v-if="isResumePage" class="page-card resume-page">
          <header class="panel-header page-header">
            <div>
              <p class="eyebrow">Resume Studio</p>
              <h3>个人简历</h3>
              <p class="panel-subtle">{{ hasResumeContent ? "这份简历会作为模拟面试的个性化追问上下文。" : "你还没有简历，先填写模块或上传已有简历。" }}</p>
            </div>
            <div class="panel-header-actions">
              <input ref="resumeFileInputRef" class="profile-file-input" type="file" accept=".txt,.md,.docx" @change="onResumeFileChange" />
              <button class="ghost-btn" type="button" :disabled="resumeUploadBusy" @click="openResumeFilePicker">
                {{ resumeUploadBusy ? "解析中..." : "上传简历" }}
              </button>
              <button v-if="!resumeEditMode" class="ghost-btn" type="button" @click="resumeEditMode = true">
                编辑简历
              </button>
              <button v-if="resumeEditMode && hasResumeContent" class="ghost-btn" type="button" @click="resumeEditMode = false">
                收起编辑
              </button>
              <button v-if="resumeEditMode" class="primary-btn" type="button" :disabled="resumeBusy" @click="saveResumeProfile">
                {{ resumeBusy ? "保存中..." : "保存简历" }}
              </button>
            </div>
          </header>

          <div class="resume-workspace" :class="{ editing: resumeEditMode, previewing: !resumeEditMode }">
            <section v-if="resumeEditMode" class="resume-editor-panel">
              <div class="resume-section-head">
                <span>基础信息</span>
              </div>
              <div class="resume-form-grid">
                <input v-model="resumeData.basics.name" class="auth-input" placeholder="姓名" />
                <input v-model="resumeData.basics.target" class="auth-input" placeholder="目标岗位，如 C++ 后端工程师" />
                <input v-model="resumeData.basics.email" class="auth-input" placeholder="邮箱" />
                <input v-model="resumeData.basics.phone" class="auth-input" placeholder="手机号" />
                <input v-model="resumeData.basics.city" class="auth-input" placeholder="城市" />
              </div>
              <textarea v-model="resumeData.basics.summary" class="auth-input resume-textarea" placeholder="个人优势摘要：技术方向、项目经验、求职亮点。"></textarea>

              <div class="resume-section-head">
                <span>技能模块</span>
              </div>
              <div class="resume-form-grid">
                <input v-model="resumeData.skills.languages" class="auth-input" placeholder="语言：C++ / Python / JavaScript" />
                <input v-model="resumeData.skills.frameworks" class="auth-input" placeholder="框架：Django / Spring / Vue" />
                <input v-model="resumeData.skills.tools" class="auth-input" placeholder="工具：Git / Docker / Linux" />
                <input v-model="resumeData.skills.databases" class="auth-input" placeholder="数据库：MySQL / Redis" />
              </div>
              <input v-model="resumeData.skills.others" class="auth-input" placeholder="其他技能或证书" />

              <div class="resume-section-head">
                <span>项目经历</span>
                <button class="ghost-btn" type="button" @click="addResumeItem('projects')">添加项目</button>
              </div>
              <div v-for="(project, index) in resumeData.projects" :key="index" class="resume-repeat-block">
                <div class="resume-repeat-head">
                  <strong>项目 {{ index + 1 }}</strong>
                  <button class="ghost-btn" type="button" :disabled="resumeData.projects.length <= 1" @click="removeResumeItem('projects', index)">移除</button>
                </div>
                <div class="resume-form-grid">
                  <input v-model="project.name" class="auth-input" placeholder="项目名称" />
                  <input v-model="project.role" class="auth-input" placeholder="你的角色" />
                  <input v-model="project.period" class="auth-input" placeholder="时间" />
                  <input v-model="project.tech" class="auth-input" placeholder="技术栈" />
                </div>
                <textarea v-model="project.description" class="auth-input resume-textarea" placeholder="项目背景、核心功能、系统规模。"></textarea>
                <textarea v-model="project.highlights" class="auth-input resume-textarea" placeholder="亮点：性能优化、难点解决、量化结果。"></textarea>
              </div>

              <div class="resume-section-head">
                <span>教育经历</span>
                <button class="ghost-btn" type="button" @click="addResumeItem('education')">添加教育</button>
              </div>
              <div v-for="(edu, index) in resumeData.education" :key="index" class="resume-repeat-block compact">
                <div class="resume-form-grid">
                  <input v-model="edu.school" class="auth-input" placeholder="学校" />
                  <input v-model="edu.major" class="auth-input" placeholder="专业" />
                  <input v-model="edu.degree" class="auth-input" placeholder="学历" />
                  <input v-model="edu.period" class="auth-input" placeholder="时间" />
                </div>
                <input v-model="edu.highlights" class="auth-input" placeholder="课程、GPA、荣誉" />
              </div>

              <div class="resume-section-head">
                <span>工作/实习</span>
                <button class="ghost-btn" type="button" @click="addResumeItem('experience')">添加经历</button>
              </div>
              <div v-for="(exp, index) in resumeData.experience" :key="index" class="resume-repeat-block compact">
                <div class="resume-form-grid">
                  <input v-model="exp.company" class="auth-input" placeholder="公司" />
                  <input v-model="exp.title" class="auth-input" placeholder="职位" />
                  <input v-model="exp.period" class="auth-input" placeholder="时间" />
                </div>
                <textarea v-model="exp.description" class="auth-input resume-textarea" placeholder="职责描述"></textarea>
                <textarea v-model="exp.highlights" class="auth-input resume-textarea" placeholder="成果和亮点"></textarea>
              </div>

              <div class="resume-section-head">
                <span>附加信息</span>
              </div>
              <textarea v-model="resumeData.awards" class="auth-input resume-textarea" placeholder="竞赛、证书、开源、论文、奖项。"></textarea>
              <textarea v-model="resumeRawText" class="auth-input resume-textarea resume-raw-input" placeholder="上传简历解析出的原文，也可以手动粘贴已有简历文本。"></textarea>
              <p v-if="resumeUploadedFileName" class="feedback-muted">已上传：{{ resumeUploadedFileName }}</p>
              <p v-if="resumeError" class="auth-error">{{ resumeError }}</p>
              <p v-else-if="resumeSaved" class="profile-saved">{{ resumeSaved }}</p>
            </section>

            <section class="resume-preview-panel">
              <div class="resume-template-tabs">
                <button
                  v-for="template in RESUME_TEMPLATES"
                  :key="template.id"
                  class="role-chip"
                  :class="{ active: selectedResumeTemplate === template.id }"
                  type="button"
                  @click="selectedResumeTemplate = template.id"
                >
                  {{ template.label }}
                </button>
              </div>

              <article class="resume-preview" :class="selectedResumeTemplate">
                <div v-if="!hasResumeContent" class="resume-empty-prompt">
                  <p class="eyebrow">No Resume Yet</p>
                  <h3>还没有可展示的简历</h3>
                  <p>先填写左侧模块，或上传已有简历。保存后这里会变成正式简历预览，并用于模拟面试追问。</p>
                  <button class="primary-btn" type="button" @click="resumeEditMode = true">开始设计简历</button>
                </div>
                <template v-else>
                  <header>
                    <h2>{{ resumeData.basics.name || profileName }}</h2>
                    <p class="resume-role-line">{{ resumeData.basics.target || selectedTargetRoleMeta.label }}</p>
                    <span class="resume-contact-line">{{ [resumeData.basics.email, resumeData.basics.phone, resumeData.basics.city].filter(Boolean).join(" · ") }}</span>
                  </header>
                <section v-if="resumeData.basics.summary">
                  <h3>个人总结</h3>
                  <p>{{ resumeData.basics.summary }}</p>
                </section>
                <section v-if="resumeSkillGroups.length">
                  <h3>技能栈</h3>
                  <div class="resume-skill-list">
                    <span v-for="item in resumeSkillGroups" :key="item.label"><b>{{ item.label }}</b>{{ item.value }}</span>
                  </div>
                </section>
                <section v-if="resumeProjectList.length">
                  <h3>项目经历</h3>
                  <div v-for="project in resumeProjectList" :key="project.name || project.description" class="resume-preview-item">
                    <strong>{{ project.name || "项目经历" }}</strong>
                    <small>{{ [project.role, project.period, project.tech].filter(Boolean).join(" · ") }}</small>
                    <p>{{ project.description }}</p>
                    <p>{{ project.highlights }}</p>
                  </div>
                </section>
                <section v-if="resumeExperienceList.length">
                  <h3>工作/实习</h3>
                  <div v-for="exp in resumeExperienceList" :key="exp.company || exp.description" class="resume-preview-item">
                    <strong>{{ [exp.company, exp.title].filter(Boolean).join(" · ") }}</strong>
                    <small>{{ exp.period }}</small>
                    <p>{{ exp.description }}</p>
                    <p>{{ exp.highlights }}</p>
                  </div>
                </section>
                <section v-if="resumeEducationList.length">
                  <h3>教育经历</h3>
                  <div v-for="edu in resumeEducationList" :key="edu.school || edu.major" class="resume-preview-item">
                    <strong>{{ [edu.school, edu.major, edu.degree].filter(Boolean).join(" · ") }}</strong>
                    <small>{{ edu.period }}</small>
                    <p>{{ edu.highlights }}</p>
                  </div>
                </section>
                <section v-if="resumeData.awards">
                  <h3>附加信息</h3>
                  <p>{{ resumeData.awards }}</p>
                </section>
                <section v-if="resumeRawText && !resumeProjectList.length && !resumeExperienceList.length">
                  <h3>上传简历原文</h3>
                  <p>{{ resumeRawText.slice(0, 1200) }}</p>
                </section>
                </template>
              </article>
            </section>
          </div>
        </section>

        <section v-if="isGrowthPage" class="page-card growth-page">
          <header class="panel-header page-header">
            <div>
              <p class="eyebrow">Growth Path</p>
              <h3>成长与练习规划</h3>
            </div>
            <div class="panel-header-actions">
              <button class="ghost-btn" type="button" @click="selectPracticeDirection(growthModulePlan.target || growthTopWeaknesses[0] || '')">
                去专项练习
              </button>
              <button class="ghost-btn" type="button" @click="currentPage = 'interview'">
                去开始下一轮
              </button>
            </div>
          </header>

          <div class="growth-dashboard">
            <section class="growth-overview-panel">
              <div>
                <p class="eyebrow">Growth Summary</p>
                <h3>最近训练状态</h3>
                <p class="focus-text">{{ growthSummary }}</p>
              </div>
              <div class="growth-stat-grid">
                <article v-for="item in growthDashboardStats" :key="item.label" class="growth-stat-card" :class="item.tone">
                  <span>{{ item.label }}</span>
                  <strong>{{ item.value }}</strong>
                  <p>{{ item.note }}</p>
                </article>
              </div>
            </section>

            <section class="growth-content-grid">
              <div class="growth-stack">
                <article class="growth-panel growth-ability-panel">
                  <div class="feedback-panel-head">
                    <div>
                      <p class="eyebrow">Ability Map</p>
                      <h3>能力图谱</h3>
                    </div>
                  </div>
                  <div class="growth-ability-layout">
                    <div class="growth-radar-box">
                      <RadarChart :data="growthRadarData" />
                    </div>
                    <div>
                      <ul class="soft-list compact">
                        <li v-for="dimension in growthDimensionList" :key="dimension.key">
                          <span>{{ dimension.label }}</span>
                          <strong>{{ dimension.value ?? "--" }}</strong>
                        </li>
                      </ul>
                      <div v-if="growthTopWeaknesses.length" class="growth-weakness-strip">
                        <span>高频弱项</span>
                        <button
                          v-for="item in growthTopWeaknesses.slice(0, 4)"
                          :key="item"
                          type="button"
                          @click="selectPracticeDirection(item)"
                        >
                          {{ item }}
                        </button>
                      </div>
                    </div>
                  </div>
                </article>

                <article class="growth-panel growth-plan-panel">
                  <div class="feedback-panel-head">
                    <div>
                      <p class="eyebrow">Module Plan</p>
                      <h3>下一阶段模块计划</h3>
                    </div>
                  </div>
                  <div class="growth-module-card">
                    <span>建议训练模块</span>
                    <strong>{{ growthModulePlan.target || "核心基础模块" }}</strong>
                    <p>{{ growthModulePlan.reason || "完成更多训练后，系统会根据弱项自动推荐专项模块。" }}</p>
                  </div>
                  <ol class="action-checklist">
                    <li v-for="item in (growthModulePlan.actions || actionPlan)" :key="item">{{ item }}</li>
                  </ol>
                  <div class="growth-milestone-grid">
                    <article v-for="item in growthPlanMilestones" :key="item.title">
                      <span>{{ item.title }}</span>
                      <p>{{ item.text }}</p>
                    </article>
                  </div>
                </article>
              </div>

              <div class="growth-stack">
                <article class="growth-panel growth-performance-panel">
                  <div class="feedback-panel-head">
                    <div>
                      <p class="eyebrow">Recent Practice</p>
                      <h3>最近训练表现</h3>
                    </div>
                  </div>
                  <div v-if="growthScoreBars.length" class="growth-performance-grid">
                    <div class="growth-score-chart" aria-label="最近训练分数柱状图">
                      <div
                        v-for="item in growthScoreBars"
                        :key="item.session_id || item.label"
                        class="growth-score-bar-wrap"
                        :title="`${item.module || item.keyword || '训练'} · ${item.scoreValue}`"
                      >
                        <span>{{ item.scoreValue || "--" }}</span>
                        <div class="growth-score-bar-track">
                          <b :style="{ height: `${Math.max(8, Math.min(100, item.scoreValue || 0))}%` }"></b>
                        </div>
                        <em>{{ item.label }}</em>
                      </div>
                    </div>
                    <div class="growth-activity-list compact">
                      <article v-for="item in growthRecentActivity" :key="item.session_id">
                        <div>
                          <strong>{{ item.module }}</strong>
                          <span>{{ formatHistoryDate(item.ended_at) }} · {{ item.tasks_completed }}/{{ item.planned_questions || item.tasks_completed }} 题</span>
                        </div>
                        <b>{{ item.score ?? "--" }}</b>
                        <em>{{ item.quality_label }} · 完成度 {{ item.completion_rate }}%</em>
                      </article>
                    </div>
                  </div>
                  <p v-else class="feedback-muted">完成训练后，这里会展示最近模块、分数和完成质量。</p>
                </article>

                <article class="growth-panel growth-resource-panel">
                  <div class="feedback-panel-head">
                    <div>
                      <p class="eyebrow">Resource Pack</p>
                      <h3>补强资源</h3>
                    </div>
                  </div>
                  <ul class="resource-list">
                    <li v-for="item in growthResources" :key="item.url">
                      <a :href="item.url" target="_blank" rel="noreferrer">{{ item.title }}</a>
                      <span>{{ item.type }}</span>
                    </li>
                  </ul>
                </article>
              </div>
            </section>
          </div>
        </section>
      </main>

      <div v-if="showLearningPlanDialog" class="learning-plan-dialog-backdrop" @click.self="closeLearningPlanDialog">
        <section class="learning-plan-dialog-card">
          <div class="learning-plan-dialog-head">
            <div>
              <p class="eyebrow">Job Target Guide</p>
              <h3>选择你的求职目标</h3>
              <p>先选一个核心岗位，确认默认准备内容；也可以用招聘信息让 AI 匹配现有题库。</p>
            </div>
            <button class="ghost-btn" type="button" @click="closeLearningPlanDialog">关闭</button>
          </div>

          <div class="target-bubble-field has-active-bubble" aria-label="岗位目标选择">
            <button
              v-for="role in CORE_TARGET_ROLES"
              :key="role.id"
              class="target-bubble"
              :class="{ active: learningPlanDialogMode === 'preset' && selectedTargetRole === role.id }"
              type="button"
              @click="selectTargetRole(role.id)"
            >
              {{ role.label }}
            </button>
            <button
              class="target-bubble custom"
              :class="{ active: learningPlanDialogMode === 'custom' }"
              type="button"
              @click="selectCustomTargetRole"
            >
              自定义招聘需求
            </button>
          </div>

          <div class="learning-plan-dialog-grid">
            <section v-if="learningPlanDialogMode === 'custom'" class="learning-plan-confirm-panel">
              <div class="dialog-section-head">
                <span>招聘信息匹配</span>
                <p>粘贴 JD 后，AI 会先匹配一个最接近的岗位，并生成要准备的方向。</p>
              </div>
              <textarea
                v-model="jobDescriptionText"
                class="practice-answer-input job-plan-input"
                rows="6"
                :disabled="jobPlanBusy"
                placeholder="例如：要求熟悉 C/C++、Linux、多线程、网络编程，有高性能服务经验..."
              />
              <div class="learning-plan-dialog-actions">
                <button class="ghost-btn" type="button" :disabled="jobPlanBusy || !jobDescriptionText.trim()" @click="generateJobTrainingPlan({ markReady: false })">
                  {{ jobPlanBusy ? "生成中..." : "根据招聘信息生成" }}
                </button>
              </div>
              <p v-if="jobPlanError" class="auth-error">{{ jobPlanError }}</p>
              <div v-if="jobTrainingPlan" class="job-plan-result">
                <strong>{{ jobTrainingPlan.target_role_label || selectedTargetRoleMeta.label }}</strong>
                <p>{{ jobTrainingPlan.summary || "已根据招聘需求整理训练方向。" }}</p>
                <div class="job-coverage-grid">
                  <section class="job-coverage-block covered">
                    <span>已匹配题库</span>
                    <div class="practice-chip-list">
                      <button v-for="item in (jobTrainingPlan.matched_topics || [])" :key="item" class="practice-chip active" type="button">
                        {{ item }}
                      </button>
                      <em v-if="!(jobTrainingPlan.matched_topics || []).length">暂无直接匹配</em>
                    </div>
                  </section>
                  <section class="job-coverage-block substitute">
                    <span>相近替代</span>
                    <div class="job-substitute-list" v-if="(jobTrainingPlan.substituted_topics || []).length">
                      <div v-for="item in jobTrainingPlan.substituted_topics" :key="`${item.original}-${item.substitute}`">
                        <b>{{ item.original }}</b>
                        <small>使用</small>
                        <strong>{{ item.substitute }}</strong>
                      </div>
                    </div>
                    <em v-else>暂无替代项</em>
                  </section>
                  <section class="job-coverage-block missing">
                    <span>题库外需求</span>
                    <div class="practice-chip-list">
                      <button v-for="item in (jobTrainingPlan.missing_topics || [])" :key="item" class="practice-chip missing" type="button" title="当前题库覆盖不足，暂不进入正式训练方向">
                        {{ item }}
                      </button>
                      <em v-if="!(jobTrainingPlan.missing_topics || []).length">暂无明显缺口</em>
                    </div>
                  </section>
                </div>
              </div>
            </section>

            <section v-else class="learning-plan-confirm-panel">
              <div class="dialog-section-head">
                <span>确认准备内容</span>
                <p>{{ selectedTargetRoleMeta.label }} 默认会覆盖这些方向，后续模拟面试和专项练习会优先参考。</p>
              </div>
              <div class="role-direction-panel">
                <span>默认学习内容</span>
                <div class="practice-chip-list">
                  <button v-for="topic in roleRecommendedDirections" :key="topic" class="practice-chip active" type="button">
                    {{ topic }}
                  </button>
                </div>
              </div>
            </section>

            <section class="learning-plan-confirm-panel">
              <div class="dialog-section-head">
                <span>额外准备</span>
                <p>如果招聘或个人项目还需要补充方向，可以先点选或手动添加。</p>
              </div>
              <div class="practice-chip-list">
                <button
                  v-for="topic in supplementalFocusOptions"
                  :key="topic"
                  class="practice-chip"
                  type="button"
                  @click="addFocusTopic(topic)"
                >
                  {{ topic }}
                </button>
              </div>
              <div v-if="selectedFocusTopics.length" class="practice-chip-list selected-extra-topics">
                <button v-for="topic in selectedFocusTopics" :key="topic" class="practice-chip custom" type="button" @click="removeCustomFocusTopic(topic)">
                  {{ topic }} ×
                </button>
              </div>
              <div class="custom-focus-row">
                <input
                  v-model="customFocusTopic"
                  class="auth-input"
                  list="learning-plan-focus-options"
                  placeholder="手动添加，如 C++、Linux 内核、项目难点"
                  @keydown.enter.prevent="addCustomFocusTopic"
                />
                <button class="ghost-btn" type="button" :disabled="!customFocusTopic.trim()" @click="addCustomFocusTopic">
                  添加
                </button>
              </div>
              <datalist id="learning-plan-focus-options">
                <option v-for="topic in selectedRoleTopics" :key="topic" :value="topic" />
              </datalist>
            </section>
          </div>

          <div class="learning-plan-dialog-footer">
            <div>
              <strong>{{ selectedTargetRoleMeta.label }}</strong>
              <span>{{ roleTrainingDirections.length }} 个准备方向</span>
            </div>
            <button
              class="primary-btn"
              type="button"
              :disabled="learningPlanDialogMode === 'custom' && !jobTrainingPlan"
              @click="completeLearningPlanSetup"
            >
              确认并保存目标
            </button>
          </div>
        </section>
      </div>

      <div v-if="showProfilePanel" class="profile-panel-backdrop" @click.self="closeProfilePanel">
        <section class="side-card profile-editor-card profile-floating-panel">
          <div class="profile-panel-head">
            <div>
              <p class="eyebrow">Profile Settings</p>
              <h3>设置用户信息</h3>
            </div>
            <button class="ghost-btn" type="button" @click="closeProfilePanel">关闭</button>
          </div>
          <label class="field-label">
            名称
            <input v-model="profileForm.display_name" class="auth-input" placeholder="显示在主页和个人信息里" />
          </label>
          <label class="field-label">
            个人简介
            <textarea v-model="profileForm.bio" class="auth-input profile-bio" placeholder="例如：正在准备后端岗位，希望重点提升接口设计和表达清晰度。"></textarea>
          </label>
          <label class="field-label">
            头像
            <input
              ref="profileFileInputRef"
              class="profile-file-input"
              type="file"
              accept="image/*"
              @change="onAvatarFileChange"
            />
          </label>
          <div class="avatar-editor">
            <div class="avatar-editor-preview">
              <p class="summary-label">头像预览</p>
              <div class="profile-editor-avatar">
                <img v-if="profileAvatarDisplayUrl" class="avatar-image" :src="profileAvatarDisplayUrl" :alt="profileName" />
                <span v-else>{{ profileInitial }}</span>
              </div>
              <p class="profile-helper-text">
                {{ profileForm.avatar ? "裁剪结果已应用，保存后会更新到个人资料。" : currentUser?.avatar_url && !profileForm.remove_avatar ? "当前显示的是你已保存的头像。" : "点击设置头像后选择图片，再进行方形裁剪。" }}
              </p>
              <div class="avatar-preview-actions">
                <button class="ghost-btn" type="button" @click="openAvatarFilePicker">
                  设置头像
                </button>
                <button class="ghost-btn" type="button" :disabled="!currentUser?.avatar_url && !profileForm.avatar" @click="removeCurrentAvatar">
                  移除头像
                </button>
              </div>
            </div>

            <div v-if="avatarSourceUrl" class="avatar-crop-panel">
              <div
                class="avatar-crop-surface"
                :class="{ ready: avatarSourceUrl }"
                @mousedown="startAvatarDrag"
              >
                <img
                  v-if="avatarSourceUrl"
                  class="avatar-crop-image"
                  :src="avatarSourceUrl"
                  :alt="avatarPendingName || '待裁剪头像'"
                  :style="{
                    width: `${avatarDisplayWidth}px`,
                    height: `${avatarDisplayHeight}px`,
                    transform: `translate(calc(-50% + ${avatarCrop.x}px), calc(-50% + ${avatarCrop.y}px))`,
                  }"
                  draggable="false"
                />
                <div class="avatar-crop-mask"></div>
                <div class="avatar-crop-frame"></div>
                <p v-if="!avatarSourceUrl" class="avatar-crop-placeholder">选择图片后，在这里框选头像区域</p>
              </div>

              <label class="field-label avatar-zoom-control">
                缩放
                <input
                  type="range"
                  :min="avatarCrop.minScale"
                  :max="Math.max(avatarCrop.minScale, avatarCrop.minScale * 3)"
                  :step="0.01"
                  :value="avatarCrop.scale"
                  :disabled="!avatarSourceUrl"
                  @input="handleAvatarZoomInput"
                />
              </label>

              <div class="avatar-editor-actions">
                <button class="ghost-btn" type="button" :disabled="!avatarSourceUrl" @click="resetAvatarCrop">
                  重置裁剪
                </button>
                <button class="primary-btn" type="button" :disabled="!avatarSourceUrl" @click="applyAvatarCrop">
                  应用头像
                </button>
              </div>
            </div>
          </div>
          <p v-if="profileError" class="auth-error">{{ profileError }}</p>
          <p v-else-if="profileSaved" class="profile-saved">{{ profileSaved }}</p>
          <button class="primary-btn" :disabled="profileBusy" @click="saveProfile">
            {{ profileBusy ? "保存中..." : "保存个人资料" }}
          </button>
        </section>
      </div>

    </div>

      <div v-if="showTranscriptEditDialog" class="transcript-dialog-backdrop" @click.self="cancelTranscriptEdit">
        <section class="transcript-dialog-card">
          <div class="transcript-dialog-head">
            <div>
              <p class="eyebrow">Voice Review</p>
              <h3>确认语音识别结果</h3>
            </div>
            <button class="ghost-btn" type="button" @click="cancelTranscriptEdit">取消</button>
          </div>
          <p class="transcript-dialog-hint">
            请核对以下识别内容，修改后点击"确认发送"提交给 AI 面试官。
          </p>
          <textarea
            v-model="transcriptEditText"
            class="transcript-dialog-input"
            placeholder="识别结果将显示在这里，你可以直接修改..."
            rows="5"
            @keydown.ctrl.enter.prevent="confirmTranscriptEdit"
            @keydown.meta.enter.prevent="confirmTranscriptEdit"
          />
          <p class="transcript-dialog-shortcut">Ctrl + Enter 可快速确认发送</p>
          <div class="transcript-dialog-actions">
            <button class="ghost-btn" type="button" @click="cancelTranscriptEdit">取消</button>
            <button
              class="primary-btn"
              type="button"
              :disabled="!transcriptEditText.trim() || voiceTranscriptSubmitting"
              @click="confirmTranscriptEdit"
            >
              {{ voiceTranscriptSubmitting ? "发送中..." : "确认发送" }}
            </button>
          </div>
        </section>
      </div>
  </div>
</template>
