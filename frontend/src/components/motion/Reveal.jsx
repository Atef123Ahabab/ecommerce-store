import { motion } from "framer-motion";
import { useInView } from "react-intersection-observer";
import { tokens } from "../../theme/tokens";

export const Reveal = ({ children, delay = 0, y = 18, once = true }) => {
  const { ref, inView } = useInView({ triggerOnce: once, threshold: 0.15 });
  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ ...tokens.motion.base, delay }}
    >
      {children}
    </motion.div>
  );
};
