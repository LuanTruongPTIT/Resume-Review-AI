import { cn } from "@/src/lib/utils";
import { DotPattern } from "./dot-pattern-glow";

interface BackgroundContainerProps {
  children: React.ReactNode;
  className?: string;
  innerClassName?: string;
  dotClassName?: string;
}

interface BackgroundContainerProps {
  children: React.ReactNode;
  className?: string;
  innerClassName?: string;
  dotClassName?: string;
}

const BackgroundContainer = ({
  children,
  className,
  innerClassName,
  dotClassName,
}: BackgroundContainerProps) => {
  return (
    <section
      className={cn(
        "relative flex h-screen items-center justify-center overflow-hidden p-2 bg-linear-to-br from-pink-600 via-orange-400 to-purple-700",
        className
      )}
    >
      {/* Inner container with dark background, padding, and rounded corners */}
      <div
        className={cn(
          "relative z-10 flex h-full w-full flex-col items-center justify-center bg-zinc-950 p-8 rounded-2xl",
          innerClassName // Allow overriding or extending inner div styles
        )}
      >
        {/* Dot pattern component for visual effect */}
        <DotPattern
          cr={2} // Circle radius for dots
          glow={true} // Enable glow effect
          className={cn(
            "absolute inset-0 -z-10 text-violet-400 mask-[radial-gradient(400px_circle_at_center,white,transparent)]",
            dotClassName
          )}
        />
        {/* Render children content above the dot pattern */}
        <div className="relative z-10 w-full h-full flex flex-col items-center justify-center">
          {children}
        </div>
      </div>
    </section>
  );
};

export default BackgroundContainer;
