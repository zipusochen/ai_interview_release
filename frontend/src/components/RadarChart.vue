<script setup>
import { computed } from "vue";
import VChart from "vue-echarts";
import { use } from "echarts/core";
import { RadarChart as RadarChartType } from "echarts/charts";
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
} from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";

use([RadarChartType, TitleComponent, TooltipComponent, LegendComponent, CanvasRenderer]);

const props = defineProps({
  data: {
    type: Array,
    required: true,
    default: () => [],
  },
});

const indicators = [
  { name: "正确性", max: 100 },
  { name: "完整性", max: 100 },
  { name: "表达清晰度", max: 100 },
  { name: "逻辑表达", max: 100 },
  { name: "沟通能力", max: 100 },
  { name: "知识深度", max: 100 },
];

const option = computed(() => ({
  backgroundColor: "transparent",
  tooltip: {
    trigger: "item",
    backgroundColor: "rgba(255,255,255,0.96)",
    borderColor: "rgba(155,141,237,0.3)",
    borderWidth: 1,
    padding: [8, 14],
    textStyle: { color: "#393552", fontSize: 13, fontWeight: 600 },
    formatter: (params) => {
      const idx = params.dataIndex;
      const name = indicators[idx]?.name ?? "未知";
      return `${name}：${params.value[0].toFixed(1)}`;
    },
  },
  radar: {
    indicator: indicators,
    shape: "polygon",
    center: ["50%", "52%"],
    radius: "58%",
    splitNumber: 4,
    nameGap: 10,
    name: {
      color: "#6e6885",
      fontSize: 11,
      fontWeight: 600,
      padding: [3, 6],
    },
    splitLine: {
      lineStyle: {
        color: "rgba(155,141,237,0.2)",
        width: 1,
      },
    },
    splitArea: {
      areaStyle: {
        color: ["rgba(214,207,255,0.06)", "rgba(214,207,255,0.12)", "rgba(214,207,255,0.18)", "rgba(214,207,255,0.24)"],
      },
    },
    axisLine: {
      lineStyle: { color: "rgba(155,141,237,0.25)" },
    },
  },
  series: [
    {
      type: "radar",
      data: [
        {
          value: props.data.map(v => Math.min(100, v)),
          name: "六维能力",
          symbol: "circle",
          symbolSize: 5,
          lineStyle: {
            color: "#9b8ded",
            width: 2,
          },
          areaStyle: {
            color: {
              type: "linear",
              x: 0.5,
              y: 0,
              x2: 0.5,
              y2: 1,
              colorStops: [
                { offset: 0, color: "rgba(155,141,237,0.55)" },
                { offset: 1, color: "rgba(155,141,237,0.10)" },
              ],
            },
          },
          itemStyle: {
            color: "#9b8ded",
            borderColor: "#fff",
            borderWidth: 1.5,
          },
        },
      ],
    },
  ],
}));
</script>

<template>
  <div class="radar-chart-wrap">
    <v-chart class="radar-chart" :option="option" autoresize />
  </div>
</template>

<style scoped>
.radar-chart-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  min-width: 0;
  overflow: visible;
}
.radar-chart {
  width: 100%;
  height: 232px;
  min-width: 240px;
}
</style>
