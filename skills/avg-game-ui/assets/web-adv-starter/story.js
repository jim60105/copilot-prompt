/* Replace this file with your own script and UI strings.
 * Every line has a stable id. Saves, read history and the log store ids, so
 * edited text, inserted lines and language switches never break them. */
const LANGS = { 'zh-Hant-TW': '繁體中文', en: 'English' };

const UI = {
  title: ['雨季的來信', 'Letters from the Rain'],
  start: ['開始遊戲', 'New game'], continue: ['繼續遊戲', 'Continue'],
  load: ['讀檔', 'Load'], save: ['存檔', 'Save'], settings: ['設定', 'Settings'],
  log: ['紀錄', 'Log'], auto: ['自動', 'Auto'], skip: ['快進', 'Skip'],
  hide: ['隱藏', 'Hide UI'], show: ['顯示介面', 'Show UI'], close: ['關閉', 'Close'],
  cancel: ['取消', 'Cancel'], jump: ['回到這一句', 'Return here'],
  empty: ['空白', 'Empty'], autoslot: ['自動存檔', 'Autosave'], slot: ['存檔 {n}', 'Slot {n}'],
  saved: ['已存檔', 'Saved'], unread: ['已到未讀內容', 'Reached unread text'],
  askOverwrite: ['要覆寫這個存檔嗎？', 'Overwrite this save?'], overwrite: ['覆寫', 'Overwrite'],
  askLoad: ['讀檔後，未儲存的進度會消失。', 'Unsaved progress will be lost.'],
  askTitle: ['要回到標題畫面嗎？', 'Return to the title screen?'], toTitle: ['回標題', 'Title screen'],
  saveFailed: ['存檔失敗：瀏覽器儲存空間無法使用。', 'Save failed: browser storage is unavailable.'],
  chosen: ['選過', 'Chosen before'], choose: ['請選擇', 'Choose'], end: ['第一章　完', 'End of chapter 1'],
  language: ['語言', 'Language'], size: ['文字大小', 'Text size'], speed: ['文字速度', 'Text speed'],
  instant: ['立即顯示', 'Instant'], delay: ['自動播放停留', 'Auto-play pause'],
  opacity: ['對話框不透明度', 'Text box opacity'], font: ['字體', 'Font'],
  fontStyle: ['作品字體', 'Story'], fontPlain: ['清晰黑體', 'Plain sans'],
  contrast: ['高對比', 'High contrast'], motion: ['減少動態', 'Reduce motion'],
  skipAll: ['快進時略過未讀', 'Skip unread text'], keys: ['單鍵快捷鍵（A、S、L、H）', 'Single-key shortcuts (A, S, L, H)'],
  volMaster: ['主音量', 'Master volume'], volUi: ['系統音量', 'Interface sounds'], volBlip: ['打字音量', 'Text sounds'],
};

const CAST = {
  yu: { name: ['語安', 'Yu-an'], color: '#8fd3ff', side: 'left', pitch: 520 },
  lin: { name: ['林澄', 'Lin Cheng'], color: '#ffc48f', side: 'right', pitch: 390 },
};

const STORY = [
  { id: 'c1.scene', scene: ['第一章　車站', 'Chapter 1: Station'], bg: 'bright' },
  { id: 'c1.001', text: ['雨停了，月台上只剩下風聲。', 'The rain had stopped. Only wind was left on the platform.'] },
  { id: 'c1.002', who: 'yu', text: ['「你還記得那年夏天寄來的信嗎？」', '"Do you remember the letter that came that summer?"'] },
  { id: 'c1.003', who: 'lin', text: ['「記得……雖然我一直沒有回信。」', '"I do... though I never wrote back."'] },
  { id: 'c1.004', text: ['語安從外套口袋裡取出一只泛黃的信封，猶豫了一會兒，才把它放到長椅上。', 'Yu-an drew a yellowed envelope from her coat, hesitated, then set it on the bench.'] },
  { id: 'c1.q1', choice: [
    { id: 'open', text: ['拆開信封', 'Open the envelope'], goto: 'c1.010', set: { opened: true } },
    { id: 'wait', text: ['先問她為什麼現在才拿出來', 'Ask why she is only showing it now'], goto: 'c1.020', set: { opened: false } },
  ] },
  { id: 'c1.010', who: 'lin', text: ['信紙上只有一行字：「下一班車，別上去。」', 'The page held a single line: "Do not board the next train."'], goto: 'c1.030' },
  { id: 'c1.020', who: 'yu', text: ['「因為今天，信裡寫的車要進站了。」', '"Because the train it mentions arrives today."'], goto: 'c1.030' },
  { id: 'c1.030', bg: 'dark', text: ['遠方亮起了車頭燈。', 'Headlights appeared in the distance.'] },
  { id: 'c1.end', end: true },
];
