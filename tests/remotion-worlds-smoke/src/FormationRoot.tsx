import React from 'react';
import { registerRoot } from 'remotion';
import { FormationChoreographySmokeComposition } from './FormationChoreographySmoke';

const FormationRoot: React.FC = () => <FormationChoreographySmokeComposition />;
registerRoot(FormationRoot);
