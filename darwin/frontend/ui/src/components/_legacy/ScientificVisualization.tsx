import React from 'react';

const DummyChart = ({ title }: { title: string }) => (
  <div style={{ border: '1px dashed #ccc', padding: '20px', textAlign: 'center', margin: '10px' }}>
    <h2>{title}</h2>
    <p>This is a placeholder component.</p>
  </div>
);

export const NoveltyDistributionChart = () => <DummyChart title="NoveltyDistributionChart" />;
export const PluginPerformanceChart = () => <DummyChart title="PluginPerformanceChart" />;
export const CrossDomainRadarChart = () => <DummyChart title="CrossDomainRadarChart" />;
export const HypothesisScatterPlot = () => <DummyChart title="HypothesisScatterPlot" />;
export const RealtimeMetricsChart = () => <DummyChart title="RealtimeMetricsChart" />;

// Dummy types to satisfy the compiler
export type NoveltyTrendData = any;
export type PluginPerformanceData = any;
export type DomainCorrelationData = any;
export type HypothesisScatterData = any;
export type RealtimeMetrics = any;

// Keep a default export to be safe, though it's not used by this page
const ScientificVisualization = () => <DummyChart title="ScientificVisualization Default" />;
export default ScientificVisualization;