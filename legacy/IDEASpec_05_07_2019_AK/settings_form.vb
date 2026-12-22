Public Class settings_form

    Private Sub settings_form_Load(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles MyBase.Load
        'PropertyGrid1.SelectedObject = My.Settings
        'My.Settings.deviceVersion.Is()
        PropertyGrid1.SelectedObject = My.Settings
        'PropertyGrid1.PropertyTabs.Item(


        'PropertyGrid1.i()
        ' Attribute for the user-scope settings.
        'Dim userAttr As New System.Configuration.UserScopedSettingAttribute
        'Dim attrs As New System.ComponentModel.AttributeCollection(userAttr)
        'PropertyGrid1.BrowsableAttributes = attrs

    End Sub

    Private Sub PropertyGrid1_Click(ByVal sender As System.Object, ByVal e As System.EventArgs) Handles PropertyGrid1.Click

    End Sub




    Private Sub PropertyGrid1_SelectedGridItemChanged(ByVal sender As System.Object, ByVal e As System.Windows.Forms.SelectedGridItemChangedEventArgs) Handles PropertyGrid1.SelectedGridItemChanged
        'ListBox1.Items.Add(PropertyGrid1.SelectedGridItem.PropertyDescriptor.DisplayName())


    End Sub

    Private Sub PropertyGrid1_PropertyValueChanged(ByVal s As System.Object, ByVal e As System.Windows.Forms.PropertyValueChangedEventArgs) Handles PropertyGrid1.PropertyValueChanged
        ListBox1.Items.Add(PropertyGrid1.SelectedGridItem.PropertyDescriptor.DisplayName())
        ListBox1.Items.Add(PropertyGrid1.SelectedGridItem.Value())
    End Sub
End Class