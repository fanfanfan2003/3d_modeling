"""Run without a GPU. Real Blender smoke runs are documented in README.md."""
import importlib.util
import sys
import unittest
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).parent


def load(name):
    spec=importlib.util.spec_from_file_location('test_'+name,HERE/(name+'.py'))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


runner=load('render')


class Selection(unittest.TestCase):
    def select(self,requested,devices):
        obj=[SimpleNamespace(name='Test '+kind,type=kind,use=False) for kind in devices]
        prefs=SimpleNamespace(devices=obj,refresh_devices=lambda:None)
        addons={'cycles':SimpleNamespace(preferences=prefs)}
        bpy=SimpleNamespace(context=SimpleNamespace(preferences=SimpleNamespace(addons=addons)))
        scene=SimpleNamespace(cycles=SimpleNamespace(device='CPU'))
        info={}
        with patch.dict(sys.modules,bpy=bpy):
            job=load('cycles_job')
            job.configure(scene,requested,info)
        return scene,info,[p.type for p in obj if p.use]

    def test_optix_excludes_cuda_and_cpu(self):
        s,d,active=self.select('OPTIX',['CPU','CUDA','OPTIX'])
        self.assertEqual(active,['OPTIX'])
        self.assertEqual(s.cycles.device,'GPU')
        self.assertEqual(d['chosen'],'OPTIX')

    def test_missing_optix_requires_explicit_choice(self):
        for available in [['CPU'],['CPU','CUDA'],[]]:
            s,d,active=self.select('OPTIX',available)
            self.assertIn('issue',d)
            self.assertNotIn('chosen',d)
            self.assertFalse(active)

    def test_cpu_explicit(self):
        s,d,_=self.select('CPU',['CPU','CUDA','OPTIX'])
        self.assertEqual(s.cycles.device,'CPU')
        self.assertEqual(d['chosen'],'CPU')

    def test_memory(self):
        with patch.object(runner.shutil,'which',return_value='nvidia-smi'):
            with patch.object(runner.subprocess,'check_output',
                              return_value='NVIDIA GeForce RTX 5060 Laptop GPU, 580.00, 8151, 6400\n'):
                self.assertEqual(runner.accelerator()[0]['free_MiB'],6400)
            with patch.object(runner.subprocess,'check_output',return_value='not available'):
                self.assertIsNone(runner.accelerator())

    def test_executable(self):
        self.assertEqual(runner.blender_path(sys.executable),Path(sys.executable).resolve())

    def test_versioned_input(self):
        for year in ('2017','2025'):
            self.assertEqual(runner.source(year,'v2'),Path('v2/model')/f'jiangyin-{year}.blend')


if __name__=='__main__':
    unittest.main()
