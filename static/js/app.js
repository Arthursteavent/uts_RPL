/**
 * PantauPangan - Controller Dashboard Real-time (Clean & Minimalist)
 */

document.addEventListener('DOMContentLoaded', () => {
    const state = {
        levelId: 1,
        commodities: [],
        meta: {},
        stats: {},
        searchQuery: '',
        trendFilter: 'all',
        sortBy: 'name_asc',
        isLoading: false,
        isChartVisible: true,
    };

    // DOM Elements
    const cardGridView = document.getElementById('cardGridView');
    const emptyState = document.getElementById('emptyState');
    const searchInput = document.getElementById('searchInput');
    const clearSearchBtn = document.getElementById('clearSearchBtn');
    const trendFilterSelect = document.getElementById('trendFilter');
    const sortFilterSelect = document.getElementById('sortFilter');
    const manualRefreshBtn = document.getElementById('manualRefreshBtn');
    const refreshIcon = document.getElementById('refreshIcon');
    const liveStatusBadge = document.getElementById('liveStatusBadge');
    const liveStatusText = document.getElementById('liveStatusText');
    const surveyDateBadge = document.getElementById('surveyDateBadge');
    const statusAlert = document.getElementById('statusAlert');
    const statusAlertMsg = document.getElementById('statusAlertMsg');
    const resetFilterBtn = document.getElementById('resetFilterBtn');
    const exportNavBtn = document.getElementById('exportNavBtn');
    const toggleChartBtn = document.getElementById('toggleChartBtn');
    const chartContainer = document.getElementById('chartContainer');

    // KPI Elements
    const kpiTotalEl = document.getElementById('kpiTotal');
    const kpiAvgPriceEl = document.getElementById('kpiAvgPrice');
    const kpiAvgChangeBadge = document.getElementById('kpiAvgChangeBadge');
    const kpiTopGainerName = document.getElementById('kpiTopGainerName');
    const kpiTopGainerValue = document.getElementById('kpiTopGainerValue');
    const kpiTopGainerPrice = document.getElementById('kpiTopGainerPrice');
    const kpiTopLoserName = document.getElementById('kpiTopLoserName');
    const kpiTopLoserValue = document.getElementById('kpiTopLoserValue');
    const kpiTopLoserPrice = document.getElementById('kpiTopLoserPrice');

    // Modal Elements
    const detailModal = document.getElementById('detailModal');
    const closeModalBtn = document.getElementById('closeModalBtn');
    const modalCloseActionBtn = document.getElementById('modalCloseActionBtn');
    const modalName = document.getElementById('modalName');
    const modalUnit = document.getElementById('modalUnit');
    const modalIcon = document.getElementById('modalIcon');
    const modalToday = document.getElementById('modalToday');
    const modalYesterday = document.getElementById('modalYesterday');
    const modalGapNominal = document.getElementById('modalGapNominal');
    const modalGapPercent = document.getElementById('modalGapPercent');
    const modalDirection = document.getElementById('modalDirection');

    let priceChart = null;

    function formatRupiah(value) {
        if (!value && value !== 0) return 'Rp 0';
        return 'Rp ' + Number(value).toLocaleString('id-ID', { maximumFractionDigits: 0 });
    }

    function formatPercent(value) {
        if (!value && value !== 0) return '0.00%';
        const sign = value > 0 ? '+' : '';
        return `${sign}${Number(value).toFixed(2)}%`;
    }

    function showToast(message, type = 'info') {
        const container = document.getElementById('toastContainer');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = `p-3 rounded-xl shadow-md text-xs font-bold text-white transition-all transform pointer-events-auto ${
            type === 'success' ? 'bg-emerald-600' : 'bg-slate-800'
        }`;
        toast.textContent = message;
        container.appendChild(toast);

        setTimeout(() => {
            toast.style.opacity = '0';
            setTimeout(() => toast.remove(), 300);
        }, 2500);
    }

    async function loadData(forceRefresh = false) {
        state.isLoading = true;
        if (forceRefresh && refreshIcon) refreshIcon.classList.add('animate-spin');

        try {
            const url = new URL('/api/prices', window.location.origin);
            url.searchParams.set('level_id', state.levelId);
            if (forceRefresh) url.searchParams.set('refresh', '1');

            const resp = await fetch(url.toString());
            if (!resp.ok) throw new Error(`HTTP Error: ${resp.status}`);

            const json = await resp.json();
            if (json.status !== 'success') throw new Error(json.message);

            state.commodities = json.data || [];
            state.meta = json.meta || {};
            state.stats = json.stats || {};

            updateLiveIndicator(json.meta);
            updateKPIs(json.stats, json.meta);
            renderChart(state.commodities);
            applyFilterAndRender();
            updateExportLink();

            if (forceRefresh) {
                showToast(`Data diperbarui (${state.commodities.length} komoditas)`, 'success');
            }
        } catch (err) {
            console.warn('Fetch error:', err);
            if (statusAlert) {
                statusAlertMsg.textContent = err.message || 'Gagal memuat API Bapanas';
                statusAlert.classList.remove('hidden');
            }
        } finally {
            state.isLoading = false;
            if (refreshIcon) refreshIcon.classList.remove('animate-spin');
        }
    }

    function updateExportLink() {
        if (!exportNavBtn) return;
        const url = new URL('/api/export', window.location.origin);
        url.searchParams.set('level_id', state.levelId);
        if (state.searchQuery) url.searchParams.set('q', state.searchQuery);
        if (state.trendFilter) url.searchParams.set('trend', state.trendFilter);
        if (state.sortBy) url.searchParams.set('sort', state.sortBy);
        exportNavBtn.href = url.toString();
    }

    function updateLiveIndicator(meta) {
        if (!meta) return;
        if (meta.is_live) {
            liveStatusBadge.className = 'flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold';
            liveStatusText.textContent = 'Live Bapanas';
            if (statusAlert) statusAlert.classList.add('hidden');
        } else {
            liveStatusBadge.className = 'flex items-center gap-2 px-3 py-1.5 rounded-full bg-amber-50 border border-amber-200 text-amber-800 text-xs font-semibold';
            liveStatusText.textContent = 'Snapshot Cadangan';
            if (statusAlert && meta.warning) {
                statusAlertMsg.textContent = meta.warning;
                statusAlert.classList.remove('hidden');
            }
        }
        if (surveyDateBadge) {
            surveyDateBadge.textContent = `Survei: ${meta.today_date || 'Hari ini'} (${meta.level_name || ''})`;
        }
    }

    function updateKPIs(stats, meta) {
        if (!stats) return;

        if (kpiTotalEl) kpiTotalEl.textContent = stats.total || 0;
        if (kpiAvgPriceEl) kpiAvgPriceEl.textContent = formatRupiah(stats.average_price);
        
        if (kpiAvgChangeBadge) {
            kpiAvgChangeBadge.textContent = formatPercent(stats.average_change);
            if (stats.average_change > 0) {
                kpiAvgChangeBadge.className = 'text-xs font-bold px-2 py-0.5 rounded-md bg-rose-100 text-rose-700';
            } else if (stats.average_change < 0) {
                kpiAvgChangeBadge.className = 'text-xs font-bold px-2 py-0.5 rounded-md bg-emerald-100 text-emerald-700';
            } else {
                kpiAvgChangeBadge.className = 'text-xs font-bold px-2 py-0.5 rounded-md bg-slate-100 text-slate-700';
            }
        }

        // Top Gainer
        if (stats.top_gainer && stats.top_gainer.change_percentage > 0) {
            kpiTopGainerName.textContent = stats.top_gainer.name;
            kpiTopGainerValue.textContent = formatPercent(stats.top_gainer.change_percentage);
            kpiTopGainerPrice.textContent = formatRupiah(stats.top_gainer.today);
        } else {
            kpiTopGainerName.textContent = 'Stabil';
            kpiTopGainerValue.textContent = '0.00%';
            kpiTopGainerPrice.textContent = '-';
        }

        // Top Loser
        if (stats.top_loser && stats.top_loser.change_percentage < 0) {
            kpiTopLoserName.textContent = stats.top_loser.name;
            kpiTopLoserValue.textContent = formatPercent(stats.top_loser.change_percentage);
            kpiTopLoserPrice.textContent = formatRupiah(stats.top_loser.today);
        } else {
            kpiTopLoserName.textContent = 'Stabil';
            kpiTopLoserValue.textContent = '0.00%';
            kpiTopLoserPrice.textContent = '-';
        }
    }

    function renderChart(commodities) {
        if (!commodities || commodities.length === 0) return;
        const ctx = document.getElementById('priceComparisonChart');
        if (!ctx) return;

        const topItems = [...commodities]
            .filter(c => c.today > 0)
            .sort((a, b) => b.today - a.today)
            .slice(0, 8);

        const labels = topItems.map(c => c.name.length > 15 ? c.name.substring(0, 13) + '..' : c.name);
        const todayData = topItems.map(c => c.today);
        const yesterdayData = topItems.map(c => c.yesterday);

        if (priceChart) priceChart.destroy();
        priceChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Hari Ini',
                        data: todayData,
                        backgroundColor: '#059669',
                        borderRadius: 6,
                    },
                    {
                        label: 'Kemarin',
                        data: yesterdayData,
                        backgroundColor: '#cbd5e1',
                        borderRadius: 6,
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top', labels: { boxWidth: 10, font: { size: 11, weight: 'bold' } } },
                    tooltip: {
                        callbacks: {
                            label: ctx => `${ctx.dataset.label}: ${formatRupiah(ctx.raw)}`
                        }
                    }
                },
                scales: {
                    y: {
                        ticks: {
                            callback: val => 'Rp ' + (val >= 1000 ? (val/1000) + 'k' : val),
                            font: { size: 10 }
                        },
                        grid: { color: '#f8fafc' }
                    },
                    x: {
                        ticks: { font: { size: 10 } },
                        grid: { display: false }
                    }
                }
            }
        });
    }

    function applyFilterAndRender() {
        let items = [...state.commodities];

        if (state.searchQuery) {
            const q = state.searchQuery.toLowerCase();
            items = items.filter(c => c.name.toLowerCase().includes(q));
        }

        if (state.trendFilter !== 'all') {
            items = items.filter(c => c.direction === state.trendFilter);
        }

        items.sort((a, b) => {
            switch (state.sortBy) {
                case 'name_asc': return a.name.localeCompare(b.name, 'id');
                case 'price_desc': return b.today - a.today;
                case 'price_asc': return a.today - b.today;
                case 'change_desc': return b.change_percentage - a.change_percentage;
                default: return 0;
            }
        });

        if (items.length === 0) {
            cardGridView.classList.add('hidden');
            emptyState.classList.remove('hidden');
            return;
        }

        emptyState.classList.add('hidden');
        cardGridView.classList.remove('hidden');

        cardGridView.innerHTML = items.map(c => {
            const isUp = c.direction === 'up';
            const isDown = c.direction === 'down';
            const badgeClass = isUp ? 'bg-rose-50 text-rose-700' :
                               isDown ? 'bg-emerald-50 text-emerald-700' :
                               'bg-slate-100 text-slate-700';

            return `
            <div onclick="window.openDetailModal(${c.id})" class="commodity-card bg-white rounded-2xl p-4 border border-slate-200/80 shadow-xs hover:border-slate-300 transition-all cursor-pointer flex flex-col justify-between">
                <div>
                    <div class="flex items-start justify-between gap-2 mb-2">
                        <div class="w-10 h-10 rounded-xl bg-slate-50 p-1.5 flex items-center justify-center flex-shrink-0">
                            <img src="${c.icon || ''}" alt="" class="w-full h-full object-contain" onerror="this.style.display='none'">
                        </div>
                        <span class="px-2 py-0.5 rounded-md text-[11px] font-bold ${badgeClass}">
                            ${formatPercent(c.change_percentage)}
                        </span>
                    </div>

                    <h4 class="font-bold text-xs text-slate-900 truncate" title="${c.name}">${c.name}</h4>
                    <p class="text-[10px] text-slate-400 mt-0.5">${c.unit}</p>

                    <div class="mt-3">
                        <div class="text-lg font-black text-slate-900">${formatRupiah(c.today)}</div>
                        <div class="text-[10px] text-slate-400 mt-0.5">Kemarin: ${formatRupiah(c.yesterday)}</div>
                    </div>
                </div>
            </div>
            `;
        }).join('');

        if (window.lucide) lucide.createIcons();
    }

    // Modal Detail
    window.openDetailModal = function(id) {
        const item = state.commodities.find(c => c.id === id);
        if (!item) return;

        modalName.textContent = item.name;
        modalUnit.textContent = `Satuan resmi: ${item.unit}`;
        modalToday.textContent = formatRupiah(item.today);
        modalYesterday.textContent = formatRupiah(item.yesterday);
        modalGapNominal.textContent = (item.change > 0 ? '+' : '') + formatRupiah(item.change);
        modalGapPercent.textContent = formatPercent(item.change_percentage);
        
        modalIcon.src = item.icon || '';
        modalIcon.onerror = function() { this.style.display = 'none'; };

        const isUp = item.direction === 'up';
        const isDown = item.direction === 'down';
        modalDirection.textContent = isUp ? 'Naik' : isDown ? 'Turun' : 'Stabil';
        modalDirection.className = `font-bold ${isUp ? 'text-rose-600' : isDown ? 'text-emerald-600' : 'text-slate-600'}`;

        detailModal.classList.remove('hidden');
        if (window.lucide) lucide.createIcons({ root: detailModal });
    };

    function closeModal() {
        detailModal.classList.add('hidden');
    }

    if (closeModalBtn) closeModalBtn.addEventListener('click', closeModal);
    if (modalCloseActionBtn) modalCloseActionBtn.addEventListener('click', closeModal);
    detailModal.addEventListener('click', e => { if (e.target === detailModal) closeModal(); });

    // Search & Filter Events
    let debounceTimer;
    searchInput.addEventListener('input', e => {
        state.searchQuery = e.target.value.trim();
        clearSearchBtn.classList.toggle('hidden', state.searchQuery === '');
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            applyFilterAndRender();
            updateExportLink();
        }, 120);
    });

    clearSearchBtn.addEventListener('click', () => {
        searchInput.value = '';
        state.searchQuery = '';
        clearSearchBtn.classList.add('hidden');
        applyFilterAndRender();
        updateExportLink();
    });

    trendFilterSelect.addEventListener('change', e => {
        state.trendFilter = e.target.value;
        applyFilterAndRender();
        updateExportLink();
    });

    sortFilterSelect.addEventListener('change', e => {
        state.sortBy = e.target.value;
        applyFilterAndRender();
        updateExportLink();
    });

    if (resetFilterBtn) {
        resetFilterBtn.addEventListener('click', () => {
            searchInput.value = '';
            state.searchQuery = '';
            trendFilterSelect.value = 'all';
            state.trendFilter = 'all';
            sortFilterSelect.value = 'name_asc';
            state.sortBy = 'name_asc';
            clearSearchBtn.classList.add('hidden');
            applyFilterAndRender();
            updateExportLink();
        });
    }

    // Toggle Chart
    if (toggleChartBtn) {
        toggleChartBtn.addEventListener('click', () => {
            state.isChartVisible = !state.isChartVisible;
            if (chartContainer) chartContainer.classList.toggle('hidden', !state.isChartVisible);
            toggleChartBtn.textContent = state.isChartVisible ? 'Sembunyikan Grafik' : 'Tampilkan Grafik';
        });
    }

    // Level Tabs
    const levelTabs = document.querySelectorAll('.level-tab-btn');
    levelTabs.forEach(btn => {
        btn.addEventListener('click', () => {
            const level = parseInt(btn.getAttribute('data-level'), 10);
            if (state.levelId === level) return;

            state.levelId = level;
            levelTabs.forEach(b => {
                b.className = 'level-tab-btn px-4 py-2 rounded-lg text-slate-600 hover:text-slate-900 transition-all';
            });
            btn.className = 'level-tab-btn px-4 py-2 rounded-lg bg-white text-slate-900 shadow-xs transition-all font-bold';

            loadData(false);
        });
    });

    if (manualRefreshBtn) {
        manualRefreshBtn.addEventListener('click', () => loadData(true));
    }

    // Background auto-refresh tiap 30 detik
    setInterval(() => {
        if (!state.isLoading) loadData(false);
    }, 30000);

    // Initial Load dari bootstrap data
    const initialDataEl = document.getElementById('initialData');
    if (initialDataEl && initialDataEl.textContent.trim()) {
        try {
            const initialJson = JSON.parse(initialDataEl.textContent);
            if (initialJson.status === 'success' && Array.isArray(initialJson.data)) {
                state.commodities = initialJson.data;
                state.meta = initialJson.meta || {};
                state.stats = initialJson.stats || {};
                updateLiveIndicator(state.meta);
                updateKPIs(state.stats, state.meta);
                renderChart(state.commodities);
                applyFilterAndRender();
                updateExportLink();
            } else {
                loadData(false);
            }
        } catch (e) {
            loadData(false);
        }
    } else {
        loadData(false);
    }
});
