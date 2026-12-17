import React from 'react';
import { ThreeCanvas } from '@remotion/three';
import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { Composition } from 'remotion';

/**
 * A deliberately small true-3D hero fixture.
 * All motion is a pure function of the Remotion frame; no R3F useFrame callbacks,
 * timers, random values, or asynchronous model loading.
 */
const HeroScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const reveal = interpolate(frame, [0, 22], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const turn = frame / 30;
  const pulse = 1 + Math.sin(frame / 13) * 0.025;

  return (
    <ThreeCanvas
      width={width}
      height={height}
      camera={{ position: [0, 0.2, 8.4], fov: 38 }}
      gl={{ antialias: true, alpha: false, powerPreference: 'low-power' }}
      dpr={1}
      shadows
      style={{ backgroundColor: '#F2EEE6' }}
    >
      <color attach="background" args={['#F2EEE6']} />
      <fog attach="fog" args={['#F2EEE6', 9, 18]} />
      <ambientLight intensity={0.72} />
      <directionalLight position={[-4, 6, 5]} intensity={2.1} castShadow />
      <pointLight position={[3, 1, 2]} intensity={28} color="#D99B56" distance={9} />
      <pointLight position={[-3, -2, -1]} intensity={12} color="#6F9B9B" distance={8} />

      {/* Ground plane and a quiet circular plinth establish scale and contact. */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -2.15, 0]} receiveShadow>
        <planeGeometry args={[200, 200]} />
        <meshStandardMaterial color="#E5DED2" roughness={0.94} />
      </mesh>
      <mesh position={[0, -1.82, 0]} scale={[1.9, 0.16, 1.35]} castShadow receiveShadow>
        <cylinderGeometry args={[1, 1.08, 0.22, 64]} />
        <meshPhysicalMaterial color="#C8BBA7" metalness={0.42} roughness={0.28} clearcoat={0.7} />
      </mesh>
      <mesh position={[0, -1.67, 0]} scale={[1.78, 0.035, 1.24]}>
        <cylinderGeometry args={[1, 1, 0.12, 64]} />
        <meshStandardMaterial color="#F7F1E8" metalness={0.22} roughness={0.34} />
      </mesh>

      {/* Main faceted hero object: intentionally low-poly, high-quality material response. */}
      <group position={[0, reveal * 0.08, 0]} rotation={[turn * 0.34, turn * 0.72, turn * 0.16]} scale={reveal * pulse}>
        <mesh castShadow receiveShadow>
          <icosahedronGeometry args={[1.35, 2]} />
          <meshPhysicalMaterial color="#D7E1DD" metalness={0.58} roughness={0.2} clearcoat={1} clearcoatRoughness={0.12} />
        </mesh>
        <mesh scale={0.74} rotation={[0.2, 0.4, 0]}>
          <icosahedronGeometry args={[1.35, 1]} />
          <meshPhysicalMaterial color="#B77B45" metalness={0.84} roughness={0.24} wireframe />
        </mesh>
        <mesh scale={0.34}>
          <icosahedronGeometry args={[1.35, 2]} />
          <meshStandardMaterial color="#F4C77E" emissive="#A85B20" emissiveIntensity={0.45} metalness={0.25} roughness={0.2} />
        </mesh>
      </group>

      {/* Three independent orbit planes create readable depth and parallax. */}
      <group rotation={[0.92, turn * 0.38, -0.24]} scale={reveal}>
        <mesh>
          <torusGeometry args={[2.0, 0.025, 8, 96]} />
          <meshStandardMaterial color="#A76E3D" metalness={0.82} roughness={0.24} />
        </mesh>
      </group>
      <group rotation={[-0.5, -turn * 0.29, 0.62]} scale={reveal}>
        <mesh>
          <torusGeometry args={[2.24, 0.012, 6, 96]} />
          <meshStandardMaterial color="#7B9690" metalness={0.55} roughness={0.32} />
        </mesh>
      </group>
      <mesh position={[2.02 * Math.cos(turn), 0.75 * Math.sin(turn * 0.8), 0.25]} scale={0.09}>
        <sphereGeometry args={[1, 16, 12]} />
        <meshStandardMaterial color="#E0A45D" metalness={0.7} roughness={0.2} />
      </mesh>
    </ThreeCanvas>
  );
};

const ThreeHero: React.FC = () => <HeroScene />;

export const ThreeHeroComposition: React.FC = () => (
  <Composition id="ThreeHero" component={ThreeHero} durationInFrames={90} fps={30} width={540} height={960} />
);
