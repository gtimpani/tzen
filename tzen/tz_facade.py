#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Author:   Lorenzo Furcas (TopFirmino) 
# License:  MIT – see the LICENSE file in the repository root for details.
# ---------------------------------------------------------------------------
from __future__ import annotations

import os
from pathlib import Path
from typing import List, Union

from .tz_test import *
from . import tz_constants as conf
from ._tz_loader import import_all_modules_in_directory
from .tz_tree import TzTree 
from .tz_session import TZSession
from ._tz_logging import tz_getLogger
from .tz_plugins import get_pm
from .tz_doc import tz_build_documentation

logger = tz_getLogger(__name__)

class TZFacade:

    def load_configuration_from_file(self, config_file:str) -> None:
        """ Load the configuration from a file. Supported files are .json, .yaml, .yml, .toml """
        
        if not os.path.isfile(config_file):
            raise FileNotFoundError(f"Configuration file {config_file} does not exist")
        
        file_to_dict = None
        
        if config_file.endswith(".json"):
            import json
            file_to_dict = json.load
        
        elif config_file.endswith(".yaml") or config_file.endswith(".yml"):
            import yaml
            file_to_dict = yaml.safe_load
        
        elif config_file.endswith(".toml"):
            import toml
            file_to_dict = toml.load
        
        # Load the configuration from the file
        with open(config_file, "r") as f:
            self.load_configuration(file_to_dict(f))
        
    def load_configuration(self, config:dict) -> None:
        """ Load the configuration from a dictionary """
        for k, v in config.items():
            setattr(conf, k, v)
                    
    def start_session(self, tests_folders: Union[str, List[str]], selector: str = '/', report_output_dir: str = ".", **kwargs) -> None:
        """ Start a session for one or more test folders.
        Each folder produces an independent report named report_{folder_name}.html
        placed in report_output_dir.
        """
        if isinstance(tests_folders, str):
            tests_folders = [tests_folders]

        for tests_folder in tests_folders:
            project_path = Path(tests_folder).absolute()

            # Load all the test modules from the folder
            # This triggers the filling of the TZTree
            import_all_modules_in_directory(str(project_path))

            # Filter the tree by the selector.
            # When selector is "/" it means "all tests in this folder" — resolve
            # directly to project_path to avoid collapsing to the drive root on Windows.
            if selector in ('/', ''):
                resolve_path = str(project_path)
            else:
                resolve_path = str(project_path / selector)

            organizer = TzTree().resolve(resolve_path)
            if organizer is None:
                logger.warning(f"No tests found in '{project_path.name}' (folder not in tree) — skipping.")
                continue

            # Create and run the session
            session = TZSession(organizer)
            if not session.tests:
                logger.warning(f"No tests found in '{project_path.name}' — skipping.")
                continue

            session.info.capability = project_path.name
            session.start()

            report_file = str(Path(report_output_dir) / f"report_{project_path.name}.html")
            session.build_report(report_file)
        
    def build_documentation(self, tests_folder:str, output_folder:str, requirements_file:str) -> None:
        """ Generate the documentation for the tests """
        
        project_path = Path(tests_folder).absolute()

        # Load all the test modules from the folder
        # This triggers the filling of the TZTree
        import_all_modules_in_directory(str(project_path))
        
        tz_build_documentation(TzTree(), "docs.md", output_folder)