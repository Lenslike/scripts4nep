# Scripts4nep - 工程化重构计划

## 项目结构设计

```
scripts4nep/
├── __init__.py
├── preprocessing/          # 数据预处理
│   ├── __init__.py
│   ├── xyz2poscar.py
│   ├── convert_xdatcar.py  # 合并 convert_XDATCAR2POSCAR.py 和 enhance 版本
│   └── xyz_to_lammps.py    # convertXYZtodata.py
├── augmentation/           # 数据增强与微扰
│   ├── __init__.py
│   ├── perturb_structure.py  # dpdataperturbposcar.py
│   ├── perturb_atoms.py      # dpdata_pert_atom_only.py
│   └── scale_lattice.py      # asescale.py, scale-c.py
├── analysis/               # 结果分析
│   ├── __init__.py
│   ├── rmse_plot.py        # rmse4nep.py
│   ├── force_filter.py     # screenMaxForce_removeOrselect.py
│   └── structure_dedup.py  # remov_sameSTRUC_inDiffxyz.py
├── sampling/               # 数据采样与分离
│   ├── __init__.py
│   ├── fps_separator.py    # 合并 separateXYZafterFPS_*.py
│   └── train_test_split.py # produc_set_train_and_test.py
├── workflow/               # 特定工作流
│   ├── __init__.py
│   ├── nemd/               # add_group4nemd 文件夹内容
│   │   ├── __init__.py
│   │   ├── add_group.py
│   │   └── nemd_plot.py
│   ├── interface/          # construct_interface_relate 文件夹内容
│   │   ├── __init__.py
│   │   ├── fixed_atom.py
│   │   └── interface_offset.py
│   └── vasp_postprocess/   # VASP 后处理脚本
│       ├── __init__.py
│       ├── scf_filter.py   # scf_post_deal.sh 转 Python
│       └── structure_collect.py  # carry_*.sh 转 Python
├── utils/                  # 通用工具
│   ├── __init__.py
│   ├── file_io.py          # 文件读写工具
│   ├── logger.py           # 统一日志模块
│   └── converters.py       # txt_convert2_excel.py
├── tests/                  # 测试套件
│   ├── __init__.py
│   ├── data/               # 测试数据
│   │   ├── example.xyz
│   │   ├── example_POSCAR
│   │   └── example_energy.out
│   └── test_*.py           # 各模块测试
├── setup.py                # 包安装配置
├── requirements.txt        # 依赖列表
├── .gitignore
└── README.md
```

## 重构优先级

### 第一阶段：基础设施 ✓
- [x] 创建 .gitignore
- [x] 创建 requirements.txt
- [ ] 创建目录结构

### 第二阶段：核心脚本重构
1. **高优先级** - 常用且硬编码严重的脚本
   - rmse4nep.py → analysis/rmse_plot.py
   - dpdataperturbposcar.py → augmentation/perturb_structure.py
   - convertXYZtodata.py → preprocessing/xyz_to_lammps.py

2. **中优先级** - 需要合并的冗余脚本
   - convert_XDATCAR2POSCAR*.py → preprocessing/convert_xdatcar.py
   - separateXYZafterFPS_*.py → sampling/fps_separator.py
   - asescale.py + scale-c.py → augmentation/scale_lattice.py

3. **低优先级** - Shell 脚本转 Python
   - scf_post_deal.sh → workflow/vasp_postprocess/scf_filter.py
   - remove_find_out2train_xyz*.sh → sampling/dataset_filter.py

### 第三阶段：增强功能
- 添加 argparse 支持
- 添加 logging 模块
- 添加错误处理和友好提示

### 第四阶段：文档与测试
- 更新 README
- 创建测试数据
- 编写基础测试

## 关键改进点

1. **参数化**: 所有文件路径通过命令行参数传入
2. **日志**: 使用 logging 替代 print
3. **错误处理**: 使用 pathlib 和 try-except
4. **代码复用**: 提取公共函数到 utils
5. **类型提示**: 添加类型注解提高可维护性
