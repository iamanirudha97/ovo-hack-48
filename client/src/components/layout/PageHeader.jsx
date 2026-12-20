export default function PageHeader({
  title,
  description,
  children,
}) {
  return (
    <section className="mb-8 pt-10 md:pt-14">
      <div
        className="flex flex-col justify-between gap-5
        pb-5 md:flex-row md:items-end"
      >
        <div>
          <h1 className="page-title">{title}</h1>

          {description && (
            <p className="mt-3 max-w-2xl text-sm text-muted-foreground">
              {description}
            </p>
          )}
        </div>

        {children && (
          <div className="flex items-center gap-3">
            {children}
          </div>
        )}
      </div>

      <div className="editorial-divider" />
    </section>
  )
}