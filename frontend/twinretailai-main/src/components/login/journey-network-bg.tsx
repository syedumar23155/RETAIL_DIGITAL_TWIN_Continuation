import { useEffect, useRef } from "react";

interface NodeDef {
  id: string;
  label: string;
  x: number;
  y: number;
  highIntent?: boolean;
  telemetry?: string;
}

interface EdgeDef {
  from: number;
  to: number;
  cx: number;
  cy: number;
}

interface Particle {
  edgeIndex: number;
  t: number;
  speed: number;
  color: string;
  history: Array<{ x: number; y: number }>;
}

const NODES: NodeDef[] = [
  { id: "view", label: "View", x: 0.16, y: 0.56, telemetry: "visitor-1043" },
  { id: "segment", label: "Segment", x: 0.36, y: 0.27, telemetry: "Segment: High-intent" },
  { id: "cart", label: "Add to cart", x: 0.5, y: 0.54, highIntent: true },
  { id: "rec", label: "Recommendation", x: 0.68, y: 0.25 },
  { id: "purchase", label: "Purchase", x: 0.84, y: 0.54, highIntent: true, telemetry: "buy_probability 0.82" },
];

const EDGES: EdgeDef[] = [
  { from: 0, to: 1, cx: 0.22, cy: 0.34 },
  { from: 0, to: 2, cx: 0.33, cy: 0.64 },
  { from: 1, to: 2, cx: 0.46, cy: 0.36 },
  { from: 1, to: 3, cx: 0.52, cy: 0.18 },
  { from: 2, to: 3, cx: 0.57, cy: 0.35 },
  { from: 2, to: 4, cx: 0.67, cy: 0.64 },
  { from: 3, to: 4, cx: 0.79, cy: 0.34 },
  { from: 0, to: 4, cx: 0.5, cy: 0.79 },
];

function quadPoint(
  x0: number,
  y0: number,
  cx: number,
  cy: number,
  x1: number,
  y1: number,
  t: number,
) {
  const mt = 1 - t;
  return {
    x: mt * mt * x0 + 2 * mt * t * cx + t * t * x1,
    y: mt * mt * y0 + 2 * mt * t * cy + t * t * y1,
  };
}

export function JourneyNetworkBackground() {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const colors = ["#38BDF8", "#1F6BFF", "#7C5CFF", "#D4FF3A"];

    const particles: Particle[] = Array.from({ length: 40 }, (_, i) => ({
      edgeIndex: i % EDGES.length,
      t: (i * 0.137) % 1,
      speed: 0.0022 + (i % 5) * 0.00055,
      color: colors[i % colors.length],
      history: [],
    }));

    let width = 0;
    let height = 0;
    let rafId = 0;
    let isHidden = document.visibilityState === "hidden";

    function resize() {
      if (!canvas || !ctx) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      width = Math.max(1, rect.width);
      height = Math.max(1, rect.height);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function drawFrame(now: number) {
      if (!ctx || width === 0 || height === 0) return;
      ctx.clearRect(0, 0, width, height);

      // Subtle perspective blueprint grid
      ctx.strokeStyle = "rgba(31, 107, 255, 0.07)";
      ctx.lineWidth = 1;
      const step = 56;
      for (let gx = 0; gx < width; gx += step) {
        ctx.beginPath();
        ctx.moveTo(gx, 0);
        ctx.lineTo(gx, height);
        ctx.stroke();
      }
      for (let gy = 0; gy < height; gy += step) {
        ctx.beginPath();
        ctx.moveTo(0, gy);
        ctx.lineTo(width, gy);
        ctx.stroke();
      }

      // Curved journey paths
      for (const edge of EDGES) {
        const a = NODES[edge.from];
        const b = NODES[edge.to];
        ctx.beginPath();
        ctx.moveTo(a.x * width, a.y * height);
        ctx.quadraticCurveTo(edge.cx * width, edge.cy * height, b.x * width, b.y * height);
        ctx.strokeStyle = "rgba(56, 189, 248, 0.16)";
        ctx.lineWidth = 1.25;
        ctx.stroke();
      }

      // Visitor flow particles + fading trails
      for (const p of particles) {
        const edge = EDGES[p.edgeIndex];
        const a = NODES[edge.from];
        const b = NODES[edge.to];
        if (!reducedMotion) {
          p.t += p.speed;
          if (p.t >= 1) {
            p.t = 0;
            p.edgeIndex = (p.edgeIndex + 3) % EDGES.length;
            p.history = [];
          }
        }
        const pt = quadPoint(
          a.x * width,
          a.y * height,
          edge.cx * width,
          edge.cy * height,
          b.x * width,
          b.y * height,
          p.t,
        );
        p.history.push(pt);
        if (p.history.length > 10) p.history.shift();

        for (let k = 0; k < p.history.length; k++) {
          const alpha = ((k + 1) / p.history.length) * 0.55;
          const radius = 1.1 + (k / p.history.length) * 1.4;
          ctx.beginPath();
          ctx.arc(p.history[k].x, p.history[k].y, radius, 0, Math.PI * 2);
          ctx.fillStyle = p.color;
          ctx.globalAlpha = alpha;
          ctx.fill();
        }
        ctx.globalAlpha = 1;
      }

      // Journey nodes & low-opacity monospace telemetry labels
      const pulsePhase = reducedMotion ? 0.5 : (Math.sin(now * 0.0028) + 1) * 0.5;
      for (const node of NODES) {
        const nx = node.x * width;
        const ny = node.y * height;

        if (node.highIntent) {
          const glowR = 20 + pulsePhase * 12;
          const grad = ctx.createRadialGradient(nx, ny, 2, nx, ny, glowR);
          grad.addColorStop(0, "rgba(31, 107, 255, 0.45)");
          grad.addColorStop(0.55, "rgba(124, 92, 255, 0.16)");
          grad.addColorStop(1, "rgba(5, 8, 22, 0)");
          ctx.beginPath();
          ctx.arc(nx, ny, glowR, 0, Math.PI * 2);
          ctx.fillStyle = grad;
          ctx.fill();
        }

        ctx.beginPath();
        ctx.arc(nx, ny, node.highIntent ? 5.5 : 4.2, 0, Math.PI * 2);
        ctx.fillStyle = node.highIntent ? "#38BDF8" : "#1F6BFF";
        ctx.fill();
        ctx.strokeStyle = "#EAF0FF";
        ctx.lineWidth = 1;
        ctx.stroke();

        ctx.font = '500 11px "Geist Variable", sans-serif';
        ctx.fillStyle = "rgba(234, 240, 255, 0.5)";
        ctx.textAlign = "center";
        ctx.fillText(node.label, nx, ny - 12);

        if (node.telemetry) {
          ctx.font = '500 10px "JetBrains Mono Variable", monospace';
          ctx.fillStyle = "rgba(139, 150, 184, 0.4)";
          ctx.fillText(node.telemetry, nx, ny + 18);
        }
      }
    }

    function loop(now: number) {
      if (isHidden) return;
      drawFrame(now);
      if (!reducedMotion) {
        rafId = requestAnimationFrame(loop);
      }
    }

    function handleVisibility() {
      isHidden = document.visibilityState === "hidden";
      if (!isHidden) {
        if (reducedMotion) {
          drawFrame(0);
        } else {
          cancelAnimationFrame(rafId);
          rafId = requestAnimationFrame(loop);
        }
      } else {
        cancelAnimationFrame(rafId);
      }
    }

    resize();
    drawFrame(0);
    if (!reducedMotion) {
      rafId = requestAnimationFrame(loop);
    }

    window.addEventListener("resize", resize);
    document.addEventListener("visibilitychange", handleVisibility);

    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener("resize", resize);
      document.removeEventListener("visibilitychange", handleVisibility);
    };
  }, []);

  return (
    <div
      className="pointer-events-none absolute inset-0 overflow-hidden"
      aria-hidden="true"
    >
      <div
        className="absolute inset-x-[-10%] top-[6%] h-[82%]"
        style={{
          transform: "perspective(1050px) rotateX(54deg) scale(1.08)",
          transformOrigin: "50% 48%",
          maskImage:
            "radial-gradient(ellipse 74% 64% at 50% 48%, rgba(0,0,0,0.92) 0%, rgba(0,0,0,0.38) 58%, transparent 100%)",
          WebkitMaskImage:
            "radial-gradient(ellipse 74% 64% at 50% 48%, rgba(0,0,0,0.92) 0%, rgba(0,0,0,0.38) 58%, transparent 100%)",
        }}
      >
        <canvas ref={canvasRef} className="h-full w-full" />
      </div>
    </div>
  );
}
