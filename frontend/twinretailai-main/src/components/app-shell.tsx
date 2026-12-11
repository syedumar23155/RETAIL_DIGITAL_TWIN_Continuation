import { Link, useRouterState, useNavigate } from "@tanstack/react-router";
import {
  LayoutDashboard,
  Users,
  Layers,
  Brain,
  Target,
  Workflow,
  FlaskConical,
  Network,
  Search,
  Menu,
  X,
  ChevronsLeft,
  LogOut,
  Database,
  ArrowRight,
  Moon,
  Sun,
} from "lucide-react";
import { useEffect, useState, type ReactNode, type FormEvent } from "react";
import { cn } from "@/lib/utils";
import { useAuth } from "@/lib/auth";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

const NAV = [
  { to: "/", label: "Executive Overview", icon: LayoutDashboard },
  { to: "/twin", label: "Digital Twin Explorer", icon: Users },
  { to: "/cohort", label: "Cohort Explorer", icon: Layers },
  { to: "/prediction", label: "Prediction Lab", icon: Brain },
  { to: "/recommendations", label: "Recommendation Intelligence", icon: Target },
  { to: "/simulator", label: "Journey Simulator", icon: Workflow },
  { to: "/research", label: "Model Observatory", icon: FlaskConical },
  { to: "/architecture", label: "System Architecture", icon: Network },
] as const;

export function AppShell({ children }: { children: ReactNode }) {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchId, setSearchId] = useState("");
  const [darkMode, setDarkMode] = useState(false);
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    const stored = localStorage.getItem("rdt_theme");
    const shouldUseDark =
      stored === "dark" ||
      (stored === null && window.matchMedia("(prefers-color-scheme: dark)").matches);
    setDarkMode(shouldUseDark);
    document.documentElement.classList.toggle("dark", shouldUseDark);
  }, []);

  function toggleTheme() {
    setDarkMode((current) => {
      const next = !current;
      document.documentElement.classList.toggle("dark", next);
      localStorage.setItem("rdt_theme", next ? "dark" : "light");
      return next;
    });
  }

  const displayName = user?.name ?? user?.username ?? "Administrator";
  const initials = displayName.slice(0, 2).toUpperCase();

  function handleLogout() {
    logout();
    navigate({ to: "/login", replace: true });
  }

  function handleSearchCustomer(e: FormEvent) {
    e.preventDefault();
    const cleanId = searchId.trim().replace(/^C-/i, "");
    const parsed = parseInt(cleanId, 10);
    if (!Number.isNaN(parsed) && parsed > 0) {
      navigate({ to: "/twin", search: { id: parsed } });
      setSearchId("");
      setMobileOpen(false);
    }
  }

  // Active route title for breadcrumb
  const currentNav = NAV.find((item) =>
    item.to === "/" ? pathname === "/" : pathname.startsWith(item.to),
  );

  return (
    <div className="min-h-screen w-full flex bg-background text-foreground antialiased">
      {/* Mobile Backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-900/30 backdrop-blur-xs md:hidden"
          onClick={() => setMobileOpen(false)}
          aria-hidden="true"
        />
      )}

      {/* Sidebar (Desktop & Mobile Drawer) */}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-50 flex flex-col border-r border-border bg-card transition-all duration-200 md:static md:z-30",
          mobileOpen ? "translate-x-0 w-64 shadow-xl" : "-translate-x-full md:translate-x-0",
          collapsed ? "md:w-16" : "md:w-64",
        )}
      >
        <div className="flex h-full flex-col">
          {/* Logo / Header */}
          <div className="flex items-center justify-between px-4 h-14 border-b border-border">
            <Link to="/" className="flex items-center gap-2.5 min-w-0">
              <div className="w-8 h-8 rounded-md bg-teal-800 text-white grid place-items-center font-semibold text-sm shrink-0">
                RT
              </div>
              {(!collapsed || mobileOpen) && (
                <div className="min-w-0">
                  <div className="text-xs font-bold tracking-tight text-foreground truncate">
                    Retail Digital Twin
                  </div>
                  <div className="text-[10px] text-muted-foreground tracking-wider uppercase">
                    Intelligence Workspace
                  </div>
                </div>
              )}
            </Link>
            {mobileOpen && (
              <button
                onClick={() => setMobileOpen(false)}
                className="p-1 rounded text-muted-foreground hover:text-foreground md:hidden"
                aria-label="Close menu"
              >
                <X className="w-5 h-5" />
              </button>
            )}
          </div>

          {/* Navigation Links */}
          <nav className="flex-1 overflow-y-auto p-3 space-y-1">
            {(!collapsed || mobileOpen) && (
              <div className="px-2 pb-2 text-[10px] uppercase tracking-wider font-semibold text-muted-foreground">
                Workspace
              </div>
            )}
            {NAV.map((item) => {
              const active = item.to === "/" ? pathname === "/" : pathname.startsWith(item.to);
              const Icon = item.icon;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  onClick={() => setMobileOpen(false)}
                  className={cn(
                    "flex items-center gap-3 rounded-md px-2.5 py-2 text-xs font-medium transition-colors relative group",
                    active
                      ? "text-teal-900 bg-teal-50 border-l-3 border-teal-700 font-semibold"
                      : "text-muted-foreground hover:text-foreground hover:bg-slate-100",
                  )}
                  title={collapsed && !mobileOpen ? item.label : undefined}
                >
                  <Icon
                    className={cn(
                      "w-4 h-4 shrink-0 transition-colors",
                      active
                        ? "text-teal-800"
                        : "text-muted-foreground group-hover:text-foreground",
                    )}
                  />
                  {(!collapsed || mobileOpen) && <span className="truncate">{item.label}</span>}
                </Link>
              );
            })}
          </nav>

          {/* Sidebar Footer */}
          <div className="border-t border-border p-3 space-y-2">
            {(!collapsed || mobileOpen) && (
              <div className="rounded-md bg-slate-50 border border-slate-200/80 p-2.5 text-[11px] text-slate-600 space-y-1">
                <div className="flex items-center gap-1.5 font-medium text-slate-800">
                  <Database className="w-3.5 h-3.5 text-teal-700" />
                  <span>RetailRocket Dataset</span>
                </div>
                <div className="text-[10px] text-muted-foreground">Historical: May–Sep 2015</div>
                <div className="text-[10px] text-muted-foreground font-mono">
                  DuckDB · 2.75M events
                </div>
              </div>
            )}

            <button
              onClick={() => setCollapsed((c) => !c)}
              className="hidden md:flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-xs text-muted-foreground hover:text-foreground hover:bg-slate-100 transition-colors"
              title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            >
              <ChevronsLeft
                className={cn("w-4 h-4 transition-transform", collapsed && "rotate-180")}
              />
              {!collapsed && <span>Collapse Sidebar</span>}
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 min-w-0 flex flex-col">
        {/* Top Header Bar */}
        <header className="sticky top-0 z-20 h-14 border-b border-border bg-card/95 backdrop-blur-xs">
          <div className="h-full px-4 sm:px-6 flex items-center justify-between gap-4">
            {/* Left: Mobile Toggle & Breadcrumb */}
            <div className="flex items-center gap-3 min-w-0">
              <button
                onClick={() => setMobileOpen(true)}
                className="p-1.5 rounded-md text-muted-foreground hover:text-foreground hover:bg-slate-100 md:hidden"
                aria-label="Open navigation menu"
              >
                <Menu className="w-5 h-5" />
              </button>

              <div className="flex items-center gap-1.5 text-xs text-muted-foreground truncate">
                <span className="hidden sm:inline">Workspace</span>
                <span className="hidden sm:inline">/</span>
                <span className="font-semibold text-foreground truncate">
                  {currentNav?.label ?? "Overview"}
                </span>
              </div>
            </div>

            {/* Center: Real Jump-to-Customer Search */}
            <form
              onSubmit={handleSearchCustomer}
              className="hidden sm:flex items-center relative max-w-xs w-full"
            >
              <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-muted-foreground" />
              <input
                type="text"
                value={searchId}
                onChange={(e) => setSearchId(e.target.value)}
                placeholder="Jump to visitor (e.g. 1150086)..."
                aria-label="Jump to visitor ID"
                className="w-full h-8 pl-8 pr-8 rounded-md bg-slate-50 border border-border text-xs placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-teal-700 focus:bg-white transition"
              />
              <button
                type="submit"
                className="absolute right-1.5 top-1/2 -translate-y-1/2 p-1 text-muted-foreground hover:text-teal-800"
                title="Search visitor"
                aria-label="Execute search"
              >
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </form>

            {/* Right: Environment & User Menu */}
            <div className="flex items-center gap-3 shrink-0">
              <button
                type="button"
                onClick={toggleTheme}
                className="h-8 w-8 grid place-items-center rounded-md border border-border bg-card text-muted-foreground hover:text-foreground"
                aria-label={darkMode ? "Use light theme" : "Use dark theme"}
                title={darkMode ? "Use light theme" : "Use dark theme"}
              >
                {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
              </button>
              <div className="hidden lg:flex items-center gap-1.5 px-2.5 py-1 rounded bg-slate-100 border border-slate-200 text-[11px] text-slate-700">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-600" />
                <span>Historical Analytics</span>
                <span className="text-slate-400">|</span>
                <span className="font-mono text-[10px]">XGBoost V2</span>
              </div>

              {/* User Dropdown */}
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <button
                    className="flex items-center gap-2 pl-2 pr-2.5 py-1 rounded-md hover:bg-slate-100 transition outline-none"
                    aria-label="User account menu"
                  >
                    <div className="w-7 h-7 rounded-full bg-teal-800 text-white text-xs font-semibold grid place-items-center">
                      {initials}
                    </div>
                    <span className="hidden md:inline text-xs font-medium text-foreground">
                      {displayName}
                    </span>
                  </button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end" className="w-52">
                  <DropdownMenuLabel>
                    <div className="flex flex-col">
                      <span className="text-xs font-semibold text-foreground">{displayName}</span>
                      <span className="text-[11px] font-normal text-muted-foreground">
                        {user?.username ? `@${user.username}` : "Authenticated"}
                        {user?.role ? ` · ${user.role}` : ""}
                      </span>
                    </div>
                  </DropdownMenuLabel>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem
                    onClick={handleLogout}
                    className="text-rose-700 focus:text-rose-700 cursor-pointer text-xs"
                  >
                    <LogOut className="w-3.5 h-3.5 mr-2" />
                    Sign out
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 min-w-0 bg-background">{children}</main>
      </div>
    </div>
  );
}
