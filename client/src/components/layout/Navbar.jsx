import { useState } from "react"
import { Link, NavLink } from "react-router-dom"
import { Menu, X, ArrowUpRight } from "lucide-react"

const navigation = [
  { name: "Overview", path: "/" },
  { name: "Campaigns", path: "/campaigns" },
  { name: "Creators", path: "/creators" },
  { name: "Conversations", path: "/conversations" },
]

export default function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <header className="sticky top-0 z-50 bg-black text-white">
      <div className="page-container">
        <div className="flex h-[68px] items-center justify-between">

          {/* Wordmark */}
          <Link
            to="/"
            onClick={() => setMenuOpen(false)}
            className="font-heading text-3xl font-bold italic tracking-tight"
          >
            ovo-hack 48<span className="text-ovo-red"> .</span>
          </Link>

          {/* Desktop navigation */}
          <nav className="hidden items-center gap-9 lg:flex">
            {navigation.map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === "/"}
                className={({ isActive }) =>
                  `relative text-[11px] uppercase tracking-[0.16em]
                  transition-colors duration-200 ${
                    isActive
                      ? "text-white"
                      : "text-neutral-400 hover:text-white"
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    {item.name}

                    {isActive && (
                      <span
                        className="absolute -right-2 -top-1 size-1.5
                        rounded-full bg-ovo-red"
                      />
                    )}
                  </>
                )}
              </NavLink>
            ))}
          </nav>

          {/* Reply interpreter */}
          <NavLink
            to="/reply-interpreter"
            className="group hidden items-center gap-3 border
            border-white px-5 py-3 text-[11px] uppercase
            tracking-[0.14em] transition-colors duration-200
            hover:bg-white hover:text-black lg:flex"
          >
            Reply Interpreter

            <ArrowUpRight
              size={14}
              className="text-ovo-red transition-transform
              group-hover:translate-x-0.5
              group-hover:-translate-y-0.5"
            />
          </NavLink>

          {/* Mobile menu button */}
          <button
            className="lg:hidden"
            onClick={() => setMenuOpen(!menuOpen)}
            aria-label="Toggle navigation"
            aria-expanded={menuOpen}
          >
            {menuOpen ? <X size={25} /> : <Menu size={25} />}
          </button>
        </div>
      </div>

      {/* Mobile navigation */}
      {menuOpen && (
        <nav className="border-t border-neutral-800 px-5 pb-5 lg:hidden">
          {[
            ...navigation,
            {
              name: "Reply Interpreter",
              path: "/reply-interpreter",
            },
          ].map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === "/"}
              onClick={() => setMenuOpen(false)}
              className={({ isActive }) =>
                `flex items-center justify-between border-b
                border-neutral-800 py-5 text-xs uppercase
                tracking-widest ${
                  isActive ? "text-white" : "text-neutral-400"
                }`
              }
            >
              {item.name}
              <ArrowUpRight size={16} className="text-ovo-red" />
            </NavLink>
          ))}
        </nav>
      )}
    </header>
  )
}