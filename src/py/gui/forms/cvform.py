'''
This module contains the CVForm class.

@author: Cory Banack
'''

import clr
import log

clr.AddReference('System')
from System import IntPtr, Single

clr.AddReference('System.Drawing')
from System.Drawing import Graphics, Size, SizeF

clr.AddReference('System.Windows.Forms')
from System.Windows.Forms import AutoScaleMode, CheckedListBox, DataGridView, \
   DataGridViewAutoSizeColumnMode, DataGridViewAutoSizeRowsMode, \
   DataGridViewColumnHeadersHeightSizeMode, FormBorderStyle, Keys

from persistentform import PersistentForm

#==============================================================================
class CVForm(PersistentForm):
   '''
   This class is the direct superclass of all Comic Vine Scraper forms.
   It contains functionality and default configuration that is common to
   all forms in this application.
   '''

   #===========================================================================
   def __init__(self, owner, persist_loc_key_s = "", persist_size_key_s = "" ):
      '''
      Constructs a new CVForm.
      Requires an owner parameter, which is the Form that will own this Form.
      The other two parameters are passed up to the PersistentForm superclass.
      '''
      dpi_x, _ = self.__get_screen_dpi()
      dpi_tag = int(round(dpi_x))
      if dpi_tag != 96:
         if persist_loc_key_s:
            persist_loc_key_s = "{0}@{1}dpi".format(persist_loc_key_s, dpi_tag)
         if persist_size_key_s:
            persist_size_key_s = "{0}@{1}dpi".format(persist_size_key_s, dpi_tag)

      super(CVForm, self).__init__( persist_loc_key_s, persist_size_key_s )

      # these are the default properties of all CVForms.
      self.Owner = owner
      self.Modal = False
      self.MaximizeBox = False
      self.MinimizeBox = False
      self.ShowIcon = False
      self.ShowInTaskbar = False
      self.FormBorderStyle = FormBorderStyle.FixedSingle

      self.__dpi_scaled = False


   #===========================================================================
   def __get_screen_dpi(self):
      g = Graphics.FromHwnd(IntPtr.Zero)
      try:
         return (float(g.DpiX), float(g.DpiY))
      finally:
         g.Dispose()


   #===========================================================================
   def ShowDialog(self, owner=None):
      ''' Overidden to make the ShowDialog method behave more sensibly when
          an Owner is already set on the form; i.e. now you don't have to
          re-specify that owner. '''
      if owner:
         return super(CVForm, self).ShowDialog(owner)
      elif self.Owner:
         return super(CVForm, self).ShowDialog(self.Owner)
      else:
         return super(CVForm, self).ShowDialog()

   #===========================================================================
   def __enter__(self):
      ''' Called automatically if you use this form in a python "with" block.'''
      return self


   #===========================================================================
   def __exit__(self, type, value, traceback):
      ''' Called automatically if you use this form in a python "with" block.'''

      # ensure that the form is closed and disposed in a timely manner.
      # this probably isn't strictly necessary, but it doesn't hurt.
      self.Close()
      self.Dispose()


   #===========================================================================
   def ProcessCmdKey(self, msg, keys):
      ''' Called anytime the user presses a key while this form has focus. '''

      # overidden to allow various "application wide" hotkeys
      if keys == Keys.Escape:
         # ensure that all CVForms close themselves if you press the escape key.
         self.Close()
      elif keys == Keys.Control|Keys.Shift|Keys.L:
         # ensure that the use can manually save out an application log
         log.save()
      else:
         super(CVForm, self).ProcessCmdKey(msg, keys)


   #===========================================================================
   def OnLoad(self, args):
      ''' Scales 96-DPI form layouts to the active display DPI before
          PersistentForm restores or centers window bounds. '''
      if not self.__dpi_scaled:
         self.__dpi_scaled = True
         self.__apply_dpi_scaling()
      super(CVForm, self).OnLoad(args)


   #===========================================================================
   def __apply_dpi_scaling(self):
      g = self.CreateGraphics()
      try:
         scale_x = float(g.DpiX) / 96.0
         scale_y = float(g.DpiY) / 96.0
      finally:
         g.Dispose()

      if abs(scale_x - 1.0) < 0.01 and abs(scale_y - 1.0) < 0.01:
         return

      orig_min = self.MinimumSize
      if not self.MaximumSize.IsEmpty:
         self.MaximumSize = Size(
            int(round(self.MaximumSize.Width * scale_x)),
            int(round(self.MaximumSize.Height * scale_y)))

      # Disable automatic scaling and explicitly scale the form and all
      # child controls from their hardcoded 96-DPI pixel coordinates.
      self.AutoScaleMode = AutoScaleMode.None
      self.Scale(SizeF(Single(scale_x), Single(scale_y)))

      if not orig_min.IsEmpty and self.MinimumSize == orig_min:
         self.MinimumSize = Size(
            int(round(orig_min.Width * scale_x)),
            int(round(orig_min.Height * scale_y)))

      def fix_controls(parent):
         for ctrl in parent.Controls:
            if isinstance(ctrl, CheckedListBox) and ctrl.ColumnWidth > 0:
               ctrl.ColumnWidth = int(round(ctrl.ColumnWidth * scale_x))
            elif isinstance(ctrl, DataGridView):
               ctrl.ColumnHeadersHeightSizeMode = \
                  DataGridViewColumnHeadersHeightSizeMode.AutoSize
               ctrl.AutoSizeRowsMode = \
                  DataGridViewAutoSizeRowsMode.DisplayedCells
               for col in ctrl.Columns:
                  if col.MinimumWidth > 20:
                     col.MinimumWidth = int(round(col.MinimumWidth * scale_x))
                  if col.AutoSizeMode in (DataGridViewAutoSizeColumnMode.None,
                        DataGridViewAutoSizeColumnMode.NotSet):
                     col.Width = int(round(col.Width * scale_x))
            if ctrl.Controls.Count > 0:
               fix_controls(ctrl)

      fix_controls(self)
